"use strict";

const fs = require("fs");
const path = require("path");
const { execFileSync } = require("child_process");
const { createServer } = require("../server");
const db = require("../lib/db");
const { buildReport } = require("../lib/report");
const { normalizeSubmission } = require("../lib/profile");
const { JOBS } = require("../lib/jobs");
const { QUESTIONS } = require("../lib/questions");
const { EXISTING, EMERGING } = require("../lib/careers");
const { HYPHEN, walkStrings } = require("../lib/copycheck");

const ROOT = path.join(__dirname, "..");
const FIXTURES = path.join(__dirname, "fixtures");

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function buildPdf(lines) {
  const escapePdf = (value) => value.replace(/\\/g, "\\\\").replace(/\(/g, "\\(").replace(/\)/g, "\\)");
  const content = lines.map((line, index) => {
    const y = 740 - index * 22;
    return "BT /F1 12 Tf 72 " + y + " Td (" + escapePdf(line) + ") Tj ET";
  }).join("\n");
  const bodies = [
    "<< /Type /Catalog /Pages 2 0 R >>",
    "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
    "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
    "<< /Length " + Buffer.byteLength(content) + " >>\nstream\n" + content + "\nendstream",
    "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
  ];
  let out = "%PDF-1.4\n";
  const offsets = [0];
  bodies.forEach((body, index) => {
    offsets.push(Buffer.byteLength(out));
    out += (index + 1) + " 0 obj\n" + body + "\nendobj\n";
  });
  const xrefAt = Buffer.byteLength(out);
  let xref = "xref\n0 " + (bodies.length + 1) + "\n";
  xref += "0000000000 65535 f \n";
  for (let i = 1; i <= bodies.length; i += 1) {
    xref += String(offsets[i]).padStart(10, "0") + " 00000 n \n";
  }
  out += xref;
  out += "trailer << /Size " + (bodies.length + 1) + " /Root 1 0 R >>\nstartxref\n" + xrefAt + "\n%%EOF";
  return Buffer.from(out, "latin1");
}

function buildDocx(filePath, paragraphs) {
  const script = `
import zipfile, sys
from xml.sax.saxutils import escape
path = sys.argv[1]
paras = "".join("<w:p><w:r><w:t xml:space=\\"preserve\\">%s</w:t></w:r></w:p>" % escape(p) for p in sys.argv[2].split("|"))
document = """<?xml version=\\"1.0\\" encoding=\\"UTF-8\\" standalone=\\"yes\\"?>
<w:document xmlns:w=\\"http://schemas.openxmlformats.org/wordprocessingml/2006/main\\"><w:body>%s</w:body></w:document>""" % paras
content_types = """<?xml version=\\"1.0\\" encoding=\\"UTF-8\\" standalone=\\"yes\\"?>
<Types xmlns=\\"http://schemas.openxmlformats.org/package/2006/content-types\\">
<Default Extension=\\"rels\\" ContentType=\\"application/vnd.openxmlformats-package.relationships+xml\\"/>
<Default Extension=\\"xml\\" ContentType=\\"application/xml\\"/>
<Override PartName=\\"/word/document.xml\\" ContentType=\\"application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml\\"/>
</Types>"""
rels = """<?xml version=\\"1.0\\" encoding=\\"UTF-8\\" standalone=\\"yes\\"?>
<Relationships xmlns=\\"http://schemas.openxmlformats.org/package/2006/relationships\\">
<Relationship Id=\\"rId1\\" Type=\\"http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument\\" Target=\\"word/document.xml\\"/>
</Relationships>"""
with zipfile.ZipFile(path, "w") as z:
    z.writestr("[Content_Types].xml", content_types)
    z.writestr("_rels/.rels", rels)
    z.writestr("word/document.xml", document)
`;
  execFileSync("python3", ["-c", script, filePath, paragraphs.join("|")], { stdio: "inherit" });
}

function answers(values) {
  const out = {};
  QUESTIONS.forEach((question, index) => {
    out[question.id] = values[index];
  });
  return out;
}

function assertClean(value, label) {
  walkStrings(value, (text) => {
    if (HYPHEN.test(text)) throw new Error("Hyphen in " + label + ": " + text);
  });
}

function scanBanned() {
  const banned = [/astro[a-z]*/i, /numero[a-z]*/i, /horoscope/i, /zodiac/i, /birth chart/i, /life path/i];
  const files = [];
  function walk(dir) {
    for (const name of fs.readdirSync(dir)) {
      if (name === "node_modules" || name === "test") continue;
      const full = path.join(dir, name);
      const stat = fs.statSync(full);
      if (stat.isDirectory()) walk(full);
      else if (/\.(js|html|css|md|svg|json)$/.test(name)) files.push(full);
    }
  }
  walk(ROOT);
  for (const file of files) {
    const text = fs.readFileSync(file, "utf8");
    for (const pattern of banned) {
      if (pattern.test(text)) throw new Error("Banned term " + pattern + " in " + file);
    }
  }
  const sources = ["server.js", "lib/resume.js", "lib/db.js", "lib/report.js", "lib/profile.js"]
    .map((file) => fs.readFileSync(path.join(ROOT, file), "utf8"))
    .join("\n");
  if (/writeFile|createWriteStream|appendFile/.test(sources)) {
    throw new Error("Server code must not write uploaded files");
  }
}

async function upload(base, filePath, filename, type) {
  const bytes = fs.readFileSync(filePath);
  const form = new FormData();
  form.append("resume", new Blob([bytes], { type }), filename);
  const res = await fetch(base + "/api/parse-resume", { method: "POST", body: form });
  const data = await res.json();
  return { status: res.status, data };
}

async function postReport(base, body) {
  const res = await fetch(base + "/api/report", {
    method: "POST",
    headers: { "content-type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await res.json();
  return { status: res.status, data };
}

async function main() {
  delete process.env.DATABASE_URL;
  delete process.env.ADMIN_TOKEN;
  assert(JOBS.length >= 150, "expected at least 150 jobs, got " + JOBS.length);
  assert(QUESTIONS.length === 10, "expected 10 questions");
  assert(EXISTING.length === 100, "expected 100 existing careers");
  assert(EMERGING.length === 50, "expected 50 emerging careers");
  scanBanned();

  fs.mkdirSync(FIXTURES, { recursive: true });
  const pdfPath = path.join(FIXTURES, "nurse.pdf");
  const docxPath = path.join(FIXTURES, "marketing.docx");
  fs.writeFileSync(pdfPath, buildPdf([
    "Registered Nurse",
    "8 years of experience in a hospital.",
    "Skills: patient care, empathy, mentoring, scheduling.",
  ]));
  buildDocx(docxPath, [
    "Marketing Coordinator",
    "6 years of experience in campaign planning, social media, copywriting, and stakeholder communication.",
  ]);

  const sales = normalizeSubmission({
    title: "Sales representative",
    years: 9,
    source: "dropdown",
    skills: ["Sales", "Negotiation", "Relationships"],
    answers: answers([5, 5, 5, 4, 3, 3, 2, 1, 3, 5]),
  });
  const care = normalizeSubmission({
    title: "Home health aide",
    years: 4,
    source: "dropdown",
    skills: ["Caregiving", "Empathy"],
    answers: answers([2, 3, 2, 3, 5, 5, 2, 5, 5, 2]),
  });
  const salesReport = buildReport(sales);
  const careReport = buildReport(care);
  assertClean(salesReport, "sales report");
  assertClean(careReport, "care report");
  assert(salesReport.existing.length === 10, "top 10 existing");
  assert(salesReport.emerging.length === 5, "top 5 emerging");
  assert(salesReport.existing[0].name !== careReport.existing[0].name, "profiles should not share the same top career");
  assert(/sales|broker|partnership|headhunter|wealth|real estate/i.test(salesReport.existing.slice(0, 5).map((item) => item.name).join(" ")), "sales profile should surface relationship careers");
  assert(/nurse|therapist|aide|care|nanny|paramedic|companion|doula/i.test(careReport.existing.slice(0, 6).map((item) => item.name).join(" ")), "care profile should surface care careers");
  assert(salesReport.disclaimer === "Illustrative guidance only. Not a validated psychological assessment or a prediction.");
  for (const row of salesReport.scores) {
    assert(row.score >= 0 && row.score <= 100, "score range");
  }
  assert(salesReport.plan.d30.length && salesReport.plan.d90.length && salesReport.plan.d180.length, "plan windows");

  const server = createServer();
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  const base = "http://127.0.0.1:" + server.address().port;

  try {
    const health = await fetch(base + "/health");
    assert(health.status === 200, "health");
    const boot = await (await fetch(base + "/api/bootstrap")).json();
    assert(boot.jobs.length >= 150, "bootstrap jobs");
    assert(boot.questions.length === 10, "bootstrap questions");
    assert(!JSON.stringify(boot).includes("astrology"), "bootstrap clean");

    const pdf = await upload(base, pdfPath, "nurse.pdf", "application/pdf");
    assert(pdf.status === 200, "pdf status " + pdf.status + " " + JSON.stringify(pdf.data));
    assert(pdf.data.matched === true, "pdf should match a title");
    assert(pdf.data.title === "Registered nurse", "pdf title was " + pdf.data.title);
    assert(pdf.data.years === 8, "pdf years");
    assert(pdf.data.skills.includes("Caregiving"), "pdf caregiving");
    assert(pdf.data.skills.includes("Empathy"), "pdf empathy");

    const docx = await upload(base, docxPath, "marketing.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document");
    assert(docx.status === 200, "docx status " + JSON.stringify(docx.data));
    assert(docx.data.title === "Marketing coordinator", "docx title was " + docx.data.title);
    assert(docx.data.years === 6, "docx years");
    assert(docx.data.skills.includes("Writing") || docx.data.skills.includes("Communication"), "docx skills");

    const txtPath = path.join(FIXTURES, "bookkeeper.txt");
    fs.writeFileSync(txtPath, "Bookkeeper\n11 years of experience with bookkeeping, reconciliation, and quickbooks.\n");
    const txt = await upload(base, txtPath, "notes.txt", "text/plain");
    assert(txt.status === 200 && txt.data.title === "Bookkeeper", "txt title");

    const bad = new FormData();
    bad.append("resume", new Blob([Buffer.from("not a resume")]), "old.doc");
    const badRes = await fetch(base + "/api/parse-resume", { method: "POST", body: bad });
    assert(badRes.status === 415, "doc should be rejected");

    const big = new FormData();
    big.append("resume", new Blob([Buffer.alloc(5 * 1024 * 1024 + 20, 65)]), "big.txt");
    const bigRes = await fetch(base + "/api/parse-resume", { method: "POST", body: big });
    assert(bigRes.status === 413, "oversize should be rejected, got " + bigRes.status);

    const dropdown = await postReport(base, {
      title: "Teacher",
      titleId: "teacher",
      years: 12,
      source: "dropdown",
      skills: [],
      answers: answers([3, 4, 3, 4, 4, 5, 3, 4, 4, 3]),
      name: "",
      email: "",
    });
    assert(dropdown.status === 200, "dropdown report " + JSON.stringify(dropdown.data).slice(0, 300));
    assert(dropdown.data.saved === false, "no database means not saved");
    assert(dropdown.data.report.exposure.level === "low", "teacher exposure");
    assert(dropdown.data.report.existing.length === 10, "dropdown existing");
    assertClean(dropdown.data.report, "dropdown report");

    const fromResume = await postReport(base, {
      title: pdf.data.title,
      titleId: pdf.data.titleId,
      years: pdf.data.years,
      source: "resume",
      skills: pdf.data.skills,
      answers: answers([3, 4, 2, 4, 4, 5, 3, 5, 5, 3]),
      name: "Avery Cole",
      email: "avery@example.com",
    });
    assert(fromResume.status === 200, "resume report");
    assert(fromResume.data.report.title === "Registered nurse", "resume report title");
    assert(fromResume.data.report.exposure.level === "low", "nurse exposure");
    assert(!JSON.stringify(fromResume.data).includes("patient care"), "raw resume skill phrase should not be required in the payload echo of the file");
    assertClean(fromResume.data.report, "resume report");

    const custom = await postReport(base, {
      title: "Data entry specialist",
      years: 3,
      source: "dropdown",
      skills: [],
      answers: answers([2, 2, 3, 2, 3, 3, 4, 2, 3, 2]),
    });
    assert(custom.status === 200, "custom title");
    assert(custom.data.report.exposure.level === "high", "data entry exposure");
    assert(!custom.data.report.title.includes("-"), "cleaned title");

    let admin = await fetch(base + "/api/admin/submissions");
    assert(admin.status === 503, "admin locked when token is unset");

    process.env.ADMIN_TOKEN = "test-token-value";
    admin = await fetch(base + "/api/admin/submissions", { headers: { "x-admin-token": "nope" } });
    assert(admin.status === 401, "bad token");
    admin = await fetch(base + "/api/admin/submissions", { headers: { "x-admin-token": "test-token-value" } });
    const adminBody = await admin.json();
    assert(admin.status === 200 && adminBody.storage === "off", "admin without database");
    const csv = await fetch(base + "/api/admin/export", { headers: { "x-admin-token": "test-token-value" } });
    assert(csv.status === 200, "csv export");
    assert((await csv.text()).includes("created at"), "csv header");

    process.env.DATABASE_URL = "postgres://127.0.0.1:1/none";
    const duringOutage = await postReport(base, {
      title: "Bookkeeper",
      years: 5,
      source: "dropdown",
      skills: ["Finance"],
      answers: answers([3, 3, 3, 3, 3, 3, 3, 2, 4, 3]),
      name: "Riley Quinn",
      email: "riley@example.com",
    });
    assert(duringOutage.status === 200, "report survives a down database");
    assert(duringOutage.data.saved === false, "save failure is not fatal");
    assert(duringOutage.data.report.existing.length === 10, "report still complete");

    const page = await (await fetch(base + "/")).text();
    assert(page.includes("Future Human Index"), "home page");
    assert(!HYPHEN.test(page.replace(/<[^>]+>/g, " ").replace(/\s+/g, " ")), "home page visible text has a hyphen");
  } finally {
    delete process.env.DATABASE_URL;
    delete process.env.ADMIN_TOKEN;
    await db.resetPool();
    await new Promise((resolve) => server.close(resolve));
  }

  console.log("flow tests passed (" + JOBS.length + " jobs)");
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
