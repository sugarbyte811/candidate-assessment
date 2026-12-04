"use strict";

const { JOBS, jobById, jobByTitle } = require("./jobs");
const { QUESTIONS } = require("./questions");
const { SKILL_NAMES } = require("./skills");

const FIELD_NAMES = {
  office: "Administration and office",
  service: "Customer service",
  finance: "Finance and accounting",
  retail: "Retail and hospitality",
  education: "Education",
  healthcare: "Healthcare",
  technology: "Technology",
  sales: "Sales and marketing",
  people: "Human resources",
  legal: "Legal",
  trades: "Skilled trades and logistics",
  safety: "Public safety and community",
  creative: "Creative work",
  engineering: "Engineering and science",
  general: "General",
};

const FIELD_RULES = [
  ["healthcare", ["nurse", "doctor", "physician", "clinic", "medical", "therapist", "dental", "pharm", "caregiver", "veterinar", "midwife"]],
  ["education", ["teacher", "tutor", "professor", "school", "instructor", "librarian", "principal"]],
  ["legal", ["attorney", "lawyer", "paralegal", "legal", "counsel"]],
  ["sales", ["sales", "marketing", "account executive", "account manager", "realtor", "real estate", "copywriter"]],
  ["finance", ["accountant", "bookkeep", "financ", "bank", "audit", "tax ", "payroll", "loan", "underwriter", "actuary"]],
  ["technology", ["developer", "software", "data ", "cyber", "programmer", "product manager", "designer"]],
  ["engineering", ["engineer", "scientist", "architect", "laboratory"]],
  ["people", ["recruit", "human resource", "hr "]],
  ["safety", ["police", "firefighter", "military", "security", "ranger", "chaplain", "pastor"]],
  ["trades", ["driver", "electric", "plumb", "mechanic", "construction", "weld", "hvac", "carpenter", "pilot"]],
  ["creative", ["writer", "photo", "editor", "artist", "musician", "journalist"]],
  ["retail", ["retail", "store manager", "chef", "restaurant", "hotel", "barista", "bartender"]],
  ["service", ["customer", "support", "receptionist", "dispatcher"]],
  ["office", ["admin", "assistant", "clerk", "coordinator", "receptionist"]],
];

const LOW_WORDS = ["nurse", "therapist", "teacher", "counsel", "pastor", "firefighter", "surgeon", "dentist", "nanny", "chef", "attorney", "lawyer", "electrician", "plumber", "paramedic", "caregiver", "coach", "chaplain"];
const HIGH_WORDS = ["data entry", "clerk", "bookkeep", "cashier", "teller", "transcri", "copywriter", "telemarket", "coder", "biller", "payroll", "translator", "screener"];

function fail(message) {
  const error = new Error(message);
  error.status = 400;
  return error;
}

function cleanTitle(value) {
  return String(value || "")
    .replace(/[-–—_/]+/g, " ")
    .replace(/[^\p{L}\p{N}&'. ]/gu, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 80);
}

function cleanName(value) {
  return String(value || "")
    .replace(/[^\p{L}\p{N} '&.,-]/gu, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 80);
}

function cleanEmail(value) {
  return String(value || "").trim().toLowerCase().slice(0, 160);
}

function validEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email) && !email.includes(" ");
}

function cleanYears(value) {
  if (value === "" || value == null) return null;
  const number = typeof value === "number" ? value : Number(String(value).trim());
  if (!Number.isInteger(number) || number < 0 || number > 60) return null;
  return number;
}

function inferFieldKey(title) {
  const text = title.toLowerCase();
  for (const [key, words] of FIELD_RULES) {
    if (words.some((word) => text.includes(word))) return key;
  }
  return "general";
}

function inferExposure(title) {
  const text = title.toLowerCase();
  if (LOW_WORDS.some((word) => text.includes(word))) return "low";
  if (HIGH_WORDS.some((word) => text.includes(word))) return "high";
  return "medium";
}

function resolveJob(body) {
  const title = cleanTitle(body && body.title);
  if (!title) return null;
  const byId = body.titleId ? jobById(String(body.titleId)) : null;
  if (byId && byId.title.toLowerCase() === title.toLowerCase()) {
    return {
      title: byId.title,
      field: byId.field,
      fieldKey: byId.fieldKey,
      exposure: byId.exposure,
      note: byId.note,
    };
  }
  const byName = jobByTitle(title);
  if (byName) {
    return {
      title: byName.title,
      field: byName.field,
      fieldKey: byName.fieldKey,
      exposure: byName.exposure,
      note: byName.note,
    };
  }
  const fieldKey = inferFieldKey(title);
  return {
    title,
    field: FIELD_NAMES[fieldKey] || "General",
    fieldKey,
    exposure: inferExposure(title),
    note: null,
  };
}

function normalizeSubmission(body) {
  const job = resolveJob(body || {});
  if (!job) throw fail("Choose a job title to continue.");
  const years = cleanYears(body.years);
  if (years == null) throw fail("Enter years of experience from 0 to 60.");
  const answers = {};
  const rawAnswers = body.answers || {};
  for (const question of QUESTIONS) {
    const value = Number(rawAnswers[question.id]);
    if (![1, 2, 3, 4, 5].includes(value)) throw fail("Answer all 10 questions to continue.");
    answers[question.id] = value;
  }
  const skills = Array.isArray(body.skills)
    ? body.skills.filter((skill) => SKILL_NAMES.includes(skill)).slice(0, 12)
    : [];
  let name = "";
  let email = "";
  const rawName = body.name == null ? "" : String(body.name);
  const rawEmail = body.email == null ? "" : String(body.email);
  if (rawName.trim() || rawEmail.trim()) {
    name = cleanName(rawName);
    email = cleanEmail(rawEmail);
    if (!name || !validEmail(email)) {
      throw fail("Enter your name and a valid email, or leave both blank.");
    }
  }
  const source = body.source === "resume" ? "resume" : "dropdown";
  return Object.assign({}, job, { years, answers, skills, name, email, source });
}

module.exports = {
  FIELD_NAMES,
  JOBS,
  cleanTitle,
  cleanName,
  cleanEmail,
  inferFieldKey,
  inferExposure,
  resolveJob,
  normalizeSubmission,
};
