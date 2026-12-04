"use strict";

let pool = null;
let ready = null;

function enabled() {
  return Boolean(process.env.DATABASE_URL && String(process.env.DATABASE_URL).trim());
}

function sslOption(url) {
  if (/sslmode=disable/i.test(url) || /@(localhost|127\.0\.0\.1)([:/]|$)/.test(url)) return false;
  return { rejectUnauthorized: false };
}

function getPool() {
  if (!enabled()) return null;
  if (!pool) {
    const { Pool } = require("pg");
    pool = new Pool({
      connectionString: process.env.DATABASE_URL,
      max: 3,
      connectionTimeoutMillis: 2000,
      idleTimeoutMillis: 10000,
      ssl: sslOption(process.env.DATABASE_URL),
    });
    pool.on("error", (err) => {
      console.error("postgres pool error:", err.message);
    });
  }
  return pool;
}

async function ensure() {
  const current = getPool();
  if (!current) return false;
  if (!ready) {
    ready = current.query(
      `CREATE TABLE IF NOT EXISTS career_submissions (
        id SERIAL PRIMARY KEY,
        created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
        name TEXT,
        email TEXT,
        title TEXT NOT NULL,
        field TEXT,
        years INTEGER,
        source TEXT,
        answers JSONB,
        scores JSONB,
        summary JSONB
      )`
    );
  }
  try {
    await ready;
    return true;
  } catch (err) {
    ready = null;
    throw err;
  }
}

async function saveSubmission(profile, report) {
  if (!enabled()) return { saved: false, reason: "unconfigured" };
  try {
    await ensure();
    const current = getPool();
    const scores = {};
    for (const row of report.scores) scores[row.key] = row.score;
    const summary = {
      archetype: report.archetype,
      exposure: report.exposure.level,
      existing: report.existing.map((item) => item.name),
      emerging: report.emerging.map((item) => item.name),
    };
    await current.query(
      `INSERT INTO career_submissions
        (name, email, title, field, years, source, answers, scores, summary)
       VALUES ($1,$2,$3,$4,$5,$6,$7::jsonb,$8::jsonb,$9::jsonb)`,
      [
        profile.name || null,
        profile.email || null,
        profile.title,
        profile.field,
        profile.years,
        profile.source,
        JSON.stringify(profile.answers),
        JSON.stringify(scores),
        JSON.stringify(summary),
      ]
    );
    return { saved: true };
  } catch (err) {
    ready = null;
    console.error("submission save skipped:", err.message);
    return { saved: false, reason: "unavailable" };
  }
}

async function listSubmissions(limit) {
  await ensure();
  const current = getPool();
  const { rows } = await current.query(
    `SELECT id, created_at, name, email, title, field, years, source, answers, scores, summary
     FROM career_submissions
     ORDER BY created_at DESC
     LIMIT $1`,
    [limit]
  );
  return rows;
}

async function resetPool() {
  ready = null;
  if (!pool) return;
  const current = pool;
  pool = null;
  try {
    await current.end();
  } catch (err) {
    console.error("postgres pool close:", err.message);
  }
}

module.exports = { enabled, saveSubmission, listSubmissions, resetPool };
