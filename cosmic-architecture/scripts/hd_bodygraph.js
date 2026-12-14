"use strict";

// Map ecliptic longitudes to Human Design gates with free-human-design (MIT)
// and derive type, authority, profile, channels, and centers.
// Positions are computed in Python with Astronomy Engine and passed on stdin.
// The optional AGPL swisseph backend is refused even if someone asks for it.

const fs = require("fs");
const { mapLongitudeDegrees, computeBodygraph, getBackend } = require("free-human-design");

const backend = getBackend();
if (!backend || backend.name !== "astronomia") {
  console.error("free-human-design backend must be astronomia");
  process.exit(2);
}

const BODIES = [
  ["sun", "Sun"],
  ["earth", "Earth"],
  ["moon", "Moon"],
  ["north_node", "North Node"],
  ["south_node", "South Node"],
  ["mercury", "Mercury"],
  ["venus", "Venus"],
  ["mars", "Mars"],
  ["jupiter", "Jupiter"],
  ["saturn", "Saturn"],
  ["uranus", "Uranus"],
  ["neptune", "Neptune"],
  ["pluto", "Pluto"],
];

function activations(stream, longs) {
  return BODIES.map(([body, label]) => {
    const lon = longs[label];
    if (typeof lon !== "number" || Number.isNaN(lon)) {
      throw new Error("missing longitude for " + label);
    }
    const mapped = mapLongitudeDegrees(lon);
    return {
      stream,
      body,
      label,
      gate: mapped.hexagram,
      line: mapped.line,
      color: mapped.color,
      longitude: lon,
    };
  });
}

function one(block) {
  const personality = activations("personality", block.personality);
  const design = activations("design", block.design);
  const bodygraph = computeBodygraph({ personality, design });
  return { personality, design, bodygraph };
}

const input = JSON.parse(fs.readFileSync(0, "utf8"));
const out = { backend: backend.name };
if (input.charts) {
  out.charts = {};
  for (const key of Object.keys(input.charts)) out.charts[key] = one(input.charts[key]);
} else {
  out.charts = { birth: one(input) };
}
process.stdout.write(JSON.stringify(out));
