"use strict";

const HYPHEN = /[-–—]/;

function screen(value, label) {
  if (value == null) return;
  if (typeof value === "string") {
    if (HYPHEN.test(value)) {
      throw new Error("Hyphen in visible copy (" + label + "): " + value);
    }
    return;
  }
  if (typeof value === "number" || typeof value === "boolean") return;
  if (Array.isArray(value)) {
    value.forEach((item, index) => screen(item, label + "[" + index + "]"));
    return;
  }
  if (typeof value === "object") {
    for (const [key, item] of Object.entries(value)) {
      if (key === "terms" || key === "aliases" || key === "id" || key === "fieldKey" || key === "weights") continue;
      screen(item, label + "." + key);
    }
  }
}

function walkStrings(value, visit) {
  if (value == null) return;
  if (typeof value === "string") {
    visit(value);
    return;
  }
  if (typeof value === "number" || typeof value === "boolean") return;
  if (Array.isArray(value)) {
    value.forEach((item) => walkStrings(item, visit));
    return;
  }
  if (typeof value === "object") {
    for (const item of Object.values(value)) walkStrings(item, visit);
  }
}

module.exports = { HYPHEN, screen, walkStrings };
