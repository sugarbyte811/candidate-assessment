"use strict";

const { JOBS } = require("./jobs");
const { detectSkills } = require("./skills");

const MAX_TEXT = 150000;

const ALIASES = {
  "Registered nurse": ["rn", "r.n."],
  "Licensed practical nurse": ["lpn"],
  "Certified nursing assistant": ["cna"],
  "Software developer": ["software dev"],
  "Customer service representative": ["customer service rep"],
  "Marketing coordinator": ["marketing coord"],
  "Human resources manager": ["hr manager"],
  "HR manager": ["human resources manager"],
};

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function findTerm(haystack, needle) {
  const re = new RegExp("(^|[^a-z0-9])(" + escapeRegExp(needle) + ")([^a-z0-9]|$)", "i");
  const match = re.exec(haystack);
  if (!match) return -1;
  return match.index + match[1].length;
}

function detectYears(text) {
  const explicit = text.match(/\b(\d{1,2})\s*\+?\s+years?\b/i);
  if (explicit) {
    const years = Number(explicit[1]);
    if (years >= 0 && years <= 60) return years;
  }
  const found = [];
  const re = /\b(?:19|20)\d{2}\b/g;
  let match;
  while ((match = re.exec(text))) found.push(Number(match[0]));
  if (found.length >= 2) {
    const span = Math.max.apply(null, found) - Math.min.apply(null, found);
    if (span >= 1 && span <= 60) return span;
  }
  return null;
}

function detectTitle(text) {
  const lower = text.toLowerCase();
  const head = lower.slice(0, 2200);
  const candidates = [];
  for (const job of JOBS) {
    candidates.push({ job, needle: job.title.toLowerCase() });
    const aliases = ALIASES[job.title] || [];
    for (const alias of aliases) candidates.push({ job, needle: alias.toLowerCase() });
  }
  let best = null;
  for (const candidate of candidates) {
    const inHead = findTerm(head, candidate.needle);
    const inAll = inHead >= 0 ? inHead : findTerm(lower, candidate.needle);
    if (inAll < 0) continue;
    let score = candidate.needle.length;
    if (inHead >= 0) score += 90 - Math.min(40, inHead / 80);
    else score += 8;
    if (!best || score > best.score) best = { job: candidate.job, score };
  }
  if (!best || best.score < 12) return null;
  return best.job;
}

function ensurePdfGlobals() {
  if (typeof global.DOMMatrix === "undefined") global.DOMMatrix = class DOMMatrix {};
  if (typeof global.Path2D === "undefined") global.Path2D = class Path2D {};
  if (typeof global.ImageData === "undefined") global.ImageData = class ImageData {};
}

function standaloneBytes(buffer) {
  // pdf.js reads substreams from the raw ArrayBuffer and ignores a view offset.
  // Node often parks small files inside a shared pool, so copy into a fresh buffer.
  const bytes = new Uint8Array(buffer.length);
  bytes.set(buffer);
  return bytes;
}

async function extractPdf(buffer) {
  ensurePdfGlobals();
  const loaded = require("pdf-parse");
  const parse = typeof loaded === "function" ? loaded : loaded.default;
  const data = await parse(standaloneBytes(buffer));
  return data && data.text ? data.text : "";
}

async function extractDocx(buffer) {
  const mammoth = require("mammoth");
  const result = await mammoth.extractRawText({ buffer });
  return result && result.value ? result.value : "";
}

function detectKind(filename, mime, buffer) {
  const name = String(filename || "").toLowerCase();
  const mimeType = String(mime || "").toLowerCase();
  const head = buffer.slice(0, 5).toString("latin1");
  if (name.endsWith(".doc") && !name.endsWith(".docx")) return "doc";
  if (name.endsWith(".pdf") || mimeType === "application/pdf" || head.startsWith("%PDF")) return "pdf";
  if (
    name.endsWith(".docx") ||
    mimeType === "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
  ) {
    return "docx";
  }
  if (name.endsWith(".txt") || mimeType.startsWith("text/plain")) return "txt";
  return null;
}

async function parseResume(buffer, filename, mime) {
  if (!buffer || !buffer.length) {
    const error = new Error("That file looks empty. Try another export, or enter your role instead.");
    error.status = 422;
    throw error;
  }
  const kind = detectKind(filename, mime, buffer);
  if (kind === "doc") {
    const error = new Error("Older Word files are not supported. Please export a DOCX, PDF, or TXT.");
    error.status = 415;
    throw error;
  }
  if (!kind) {
    const error = new Error("Please upload a PDF, DOCX, or TXT file.");
    error.status = 415;
    throw error;
  }
  let text = "";
  try {
    if (kind === "pdf") {
      if (!buffer.slice(0, 5).toString("latin1").startsWith("%PDF")) {
        const error = new Error("We could not read that PDF. Try another export, or enter your role instead.");
        error.status = 422;
        throw error;
      }
      text = await extractPdf(buffer);
    } else if (kind === "docx") {
      if (!(buffer[0] === 0x50 && buffer[1] === 0x4b)) {
        const error = new Error("We could not read that document. Try another export, or enter your role instead.");
        error.status = 422;
        throw error;
      }
      text = await extractDocx(buffer);
    } else {
      text = buffer.toString("utf8");
    }
  } catch (err) {
    if (err.status) throw err;
    const error = new Error("We could not read that file. Try a different export, or enter your role instead.");
    error.status = 422;
    throw error;
  }

  text = String(text || "").replace(/\u0000/g, " ").replace(/\s+/g, " ").trim().slice(0, MAX_TEXT);
  if (!text) {
    return {
      ok: true,
      matched: false,
      title: null,
      titleId: null,
      field: null,
      fieldKey: null,
      years: null,
      skills: [],
      message: "We could not find text in that file. Search for your title, or upload a text based export.",
    };
  }

  const job = detectTitle(text);
  const skills = detectSkills(text);
  const years = detectYears(text);
  if (!job) {
    return {
      ok: true,
      matched: false,
      title: null,
      titleId: null,
      field: null,
      fieldKey: null,
      years,
      skills,
      message: "We could not match a title. Search for yours, or choose Other.",
    };
  }
  return {
    ok: true,
    matched: true,
    title: job.title,
    titleId: job.id,
    field: job.field,
    fieldKey: job.fieldKey,
    years,
    skills,
    message: "We found a likely title. Please confirm it before you continue.",
  };
}

module.exports = { parseResume, detectTitle, detectYears, detectKind };
