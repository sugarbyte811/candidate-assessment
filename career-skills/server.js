"use strict";

const http = require("http");
const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const { JOBS } = require("./lib/jobs");
const { QUESTIONS, SCALE } = require("./lib/questions");
const { DISCLAIMER, buildReport } = require("./lib/report");
const { normalizeSubmission } = require("./lib/profile");
const { parseResume } = require("./lib/resume");
const db = require("./lib/db");

const PUBLIC_ROOT = path.resolve(__dirname, "public");
const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".svg": "image/svg+xml",
  ".png": "image/png",
  ".txt": "text/plain; charset=utf-8",
  ".csv": "text/csv; charset=utf-8",
};

function send(res, status, body) {
  const data = JSON.stringify(body);
  res.writeHead(status, {
    "content-type": "application/json; charset=utf-8",
    "content-length": Buffer.byteLength(data),
    "cache-control": "no-store",
  });
  res.end(data);
}

function readBody(req, limit) {
  return new Promise((resolve, reject) => {
    const chunks = [];
    let size = 0;
    req.on("data", (chunk) => {
      size += chunk.length;
      if (size > limit) {
        const error = new Error("That request is too large.");
        error.status = 413;
        reject(error);
        req.destroy();
        return;
      }
      chunks.push(chunk);
    });
    req.on("end", () => resolve(Buffer.concat(chunks)));
    req.on("error", reject);
  });
}

function readResume(req) {
  return new Promise((resolve, reject) => {
    let Busboy;
    try {
      Busboy = require("busboy");
    } catch (err) {
      reject(err);
      return;
    }
    let busboy;
    try {
      busboy = Busboy({
        headers: req.headers,
        limits: { files: 1, fileSize: 5 * 1024 * 1024, fields: 4 },
      });
    } catch (err) {
      const error = new Error("Please upload a resume file.");
      error.status = 400;
      reject(error);
      return;
    }
    const files = [];
    let settled = false;
    const fail = (error) => {
      if (settled) return;
      settled = true;
      reject(error);
    };
    busboy.on("file", (_name, file, info) => {
      const chunks = [];
      let tooBig = false;
      file.on("limit", () => {
        tooBig = true;
      });
      file.on("data", (chunk) => chunks.push(chunk));
      file.on("end", () => {
        files.push({
          filename: info.filename,
          mime: info.mimeType,
          buffer: Buffer.concat(chunks),
          tooBig,
        });
      });
    });
    busboy.on("error", fail);
    busboy.on("finish", () => {
      if (settled) return;
      settled = true;
      resolve(files[0] || null);
    });
    req.pipe(busboy);
  });
}

function adminState(req) {
  const token = process.env.ADMIN_TOKEN && String(process.env.ADMIN_TOKEN).trim();
  if (!token) return "unconfigured";
  const header = req.headers["x-admin-token"];
  const given = Array.isArray(header) ? header[0] : header || "";
  const a = crypto.createHash("sha256").update(String(given)).digest();
  const b = crypto.createHash("sha256").update(token).digest();
  return crypto.timingSafeEqual(a, b) ? "ok" : "denied";
}

function guardAdmin(req, res) {
  const state = adminState(req);
  if (state === "unconfigured") {
    send(res, 503, { error: "Admin is not configured." });
    return false;
  }
  if (state === "denied") {
    send(res, 401, { error: "That token was not accepted." });
    return false;
  }
  return true;
}

function csvCell(value) {
  let text = value == null ? "" : String(value);
  if (/^[=+@]/.test(text)) text = "'" + text;
  if (/[",\n\r]/.test(text)) return '"' + text.replace(/"/g, '""') + '"';
  return text;
}

function stamp(value) {
  const date = value instanceof Date ? value : new Date(value);
  if (Number.isNaN(date.getTime())) return "";
  return date.toLocaleString("en-US", { timeZone: "UTC", dateStyle: "medium", timeStyle: "short" });
}

function toCsv(rows) {
  const header = ["created at", "name", "email", "title", "field", "years", "source", "answers", "scores", "summary"];
  const lines = [header.join(",")];
  for (const row of rows) {
    lines.push([
      stamp(row.created_at),
      row.name || "",
      row.email || "",
      row.title || "",
      row.field || "",
      row.years == null ? "" : row.years,
      row.source || "",
      JSON.stringify(row.answers || {}),
      JSON.stringify(row.scores || {}),
      JSON.stringify(row.summary || {}),
    ].map(csvCell).join(","));
  }
  return lines.join("\n") + "\n";
}

function serveStatic(res, pathname) {
  const rel = pathname === "/" ? "/index.html" : pathname;
  const target = path.resolve(PUBLIC_ROOT, "." + rel);
  if (target !== PUBLIC_ROOT && !target.startsWith(PUBLIC_ROOT + path.sep)) {
    send(res, 403, { error: "Forbidden." });
    return;
  }
  fs.readFile(target, (err, data) => {
    if (err) {
      send(res, 404, { error: "Not found." });
      return;
    }
    const type = TYPES[path.extname(target)] || "application/octet-stream";
    res.writeHead(200, { "content-type": type, "cache-control": "no-store" });
    res.end(data);
  });
}

async function handle(req, res) {
  const url = new URL(req.url, "http://localhost");
  const pathname = decodeURIComponent(url.pathname);

  try {
    if (req.method === "GET" && pathname === "/health") {
      send(res, 200, { ok: true });
      return;
    }

    if (req.method === "GET" && pathname === "/api/bootstrap") {
      send(res, 200, {
        disclaimer: DISCLAIMER,
        scale: SCALE,
        jobs: JOBS.map((job) => ({
          id: job.id,
          title: job.title,
          field: job.field,
          fieldKey: job.fieldKey,
        })),
        questions: QUESTIONS.map((question) => ({
          id: question.id,
          prompt: question.prompt,
        })),
      });
      return;
    }

    if (req.method === "POST" && pathname === "/api/parse-resume") {
      const file = await readResume(req);
      if (!file) {
        send(res, 400, { error: "Please upload a resume file." });
        return;
      }
      if (file.tooBig || file.buffer.length > 5 * 1024 * 1024) {
        send(res, 413, { error: "Please use a file under 5 MB." });
        return;
      }
      const parsed = await parseResume(file.buffer, file.filename, file.mime);
      send(res, 200, parsed);
      return;
    }

    if (req.method === "POST" && pathname === "/api/report") {
      let body;
      try {
        body = JSON.parse((await readBody(req, 120000)).toString("utf8") || "{}");
      } catch (err) {
        if (err.status) throw err;
        const error = new Error("Please try that again.");
        error.status = 400;
        throw error;
      }
      const profile = normalizeSubmission(body);
      const report = buildReport(profile);
      const saved = await db.saveSubmission(profile, report);
      send(res, 200, { ok: true, saved: Boolean(saved.saved), report });
      return;
    }

    if (req.method === "GET" && pathname === "/api/admin/submissions") {
      if (!guardAdmin(req, res)) return;
      if (!db.enabled()) {
        send(res, 200, { storage: "off", submissions: [] });
        return;
      }
      try {
        const submissions = await db.listSubmissions(200);
        send(res, 200, {
          storage: "on",
          submissions: submissions.map((row) => ({
            id: row.id,
            createdAt: stamp(row.created_at),
            name: row.name || "",
            email: row.email || "",
            title: row.title || "",
            field: row.field || "",
            years: row.years,
            source: row.source || "",
          })),
        });
      } catch (err) {
        console.error("admin list skipped:", err.message);
        send(res, 503, { error: "The database is not reachable." });
      }
      return;
    }

    if (req.method === "GET" && pathname === "/api/admin/export") {
      if (!guardAdmin(req, res)) return;
      let csv = toCsv([]);
      if (db.enabled()) {
        try {
          const rows = await db.listSubmissions(5000);
          csv = toCsv(rows);
        } catch (err) {
          console.error("admin export skipped:", err.message);
          send(res, 503, { error: "The database is not reachable." });
          return;
        }
      }
      res.writeHead(200, {
        "content-type": "text/csv; charset=utf-8",
        "content-disposition": "attachment; filename=\"future_human_index_submissions.csv\"",
        "cache-control": "no-store",
      });
      res.end(csv);
      return;
    }

    if (req.method === "GET" && (pathname === "/admin" || pathname === "/admin/")) {
      serveStatic(res, "/admin.html");
      return;
    }

    if (req.method === "GET") {
      serveStatic(res, pathname);
      return;
    }

    send(res, 405, { error: "That action is not available." });
  } catch (err) {
    const status = err.status || 500;
    if (status >= 500) console.error(err);
    if (res.headersSent) return;
    const message = status >= 500
      ? "Something went wrong. Please try again."
      : (err.message || "Please try that again.");
    send(res, status, { error: message });
  }
}

function createServer() {
  return http.createServer(handle);
}

if (require.main === module) {
  const port = Number(process.env.PORT) || 3000;
  createServer().listen(port, "0.0.0.0", () => {
    console.log("Future Human Index listening on " + port);
  });
}

module.exports = { createServer };
