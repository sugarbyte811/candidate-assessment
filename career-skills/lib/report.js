"use strict";

const { QUESTIONS } = require("./questions");
const { TRAITS, TRAIT_LABELS, DEVELOP } = require("./traits");
const { skillsForTitle } = require("./skills");
const { EXISTING, EMERGING } = require("./careers");
const { screen } = require("./copycheck");

const DISCLAIMER = "Illustrative guidance only. Not a validated psychological assessment or a prediction.";

const EXPOSURE_LABEL = { low: "Low", medium: "Medium", high: "High" };

const EXPOSURE_COPY = {
  low: "This work depends on presence, care, or judgment that is hard to hand to software. Tools can assist. A person still is the service.",
  medium: "Software can take repetitive pieces of this work. People who add context, trust, and decisions remain hard to replace.",
  high: "A large share of the daily work can be drafted, sorted, or scripted by software. What stays human is judgment, relationships, and being accountable for the result.",
};

const EXPOSURE_NOTE = "This is a rule of thumb based on typical tasks in the role, not a forecast about your employer.";

const ARCHETYPES = [
  [["persuasion", "social"], "The Strategic Connector"],
  [["persuasion", "leadership"], "The Trusted Closer"],
  [["persuasion", "entrepreneurial"], "The Opportunity Maker"],
  [["social", "emotional"], "The Relationship Steward"],
  [["social", "leadership"], "The Room Leader"],
  [["social", "discernment"], "The People Reader"],
  [["emotional", "discernment"], "The Careful Counsel"],
  [["emotional", "handsOn"], "The Present Guide"],
  [["leadership", "trust"], "The Accountable Guide"],
  [["leadership", "entrepreneurial"], "The Venture Lead"],
  [["discernment", "trust"], "The Discretion Advisor"],
  [["technical", "entrepreneurial"], "The Reinvention Builder"],
  [["technical", "discernment"], "The Systems Judge"],
  [["handsOn", "trust"], "The Hands On Guardian"],
  [["handsOn", "emotional"], "The Present Guide"],
];

const SKILL_TRAIT = {
  Negotiation: "persuasion",
  Sales: "persuasion",
  Persuasion: "persuasion",
  Fundraising: "persuasion",
  "Public speaking": "persuasion",
  Listening: "emotional",
  Counseling: "emotional",
  Empathy: "emotional",
  "Conflict resolution": "emotional",
  Teaching: "social",
  Communication: "social",
  Relationships: "social",
  "Customer care": "social",
  Hospitality: "social",
  Leadership: "leadership",
  Coaching: "leadership",
  Training: "leadership",
  Software: "technical",
  Data: "technical",
  "Problem solving": "technical",
  Analysis: "discernment",
  Research: "discernment",
  Judgment: "discernment",
  Recruiting: "discernment",
  "Trust building": "trust",
  Safety: "trust",
  Compliance: "trust",
  "Physical skill": "handsOn",
  Caregiving: "handsOn",
  Fitness: "handsOn",
  Beauty: "handsOn",
  Adaptability: "entrepreneurial",
  Creativity: "entrepreneurial",
};

const TRAIT_SKILL = {
  persuasion: "Persuasion",
  social: "Social judgment",
  entrepreneurial: "Adaptability",
  leadership: "Leadership",
  discernment: "Discernment",
  emotional: "Emotional intelligence",
  technical: "Technical adaptability",
  handsOn: "Hands on presence",
  trust: "Accountability",
};

const VENTURES = {
  persuasion: "A small advisory practice that helps a specific kind of client decide and commit, starting with people who already trust you.",
  social: "A hosted room, a membership, or a partnership practice where your value is making the right people feel understood.",
  entrepreneurial: "A tightly scoped service you can test with three paying clients before you leave anything behind.",
  leadership: "Team coaching or an operating role where you are accountable for people, not just output.",
  discernment: "A search, matchmaking, or advisory offer where clients pay for your read of people and situations.",
  emotional: "Private support for people in a career change. Confirm any license required before you charge for counseling.",
  technical: "A practical service that sets up useful AI tools for a local business and teaches the owner what to keep human.",
  handsOn: "A direct service practice where clients pay for your presence, your hands, and your standard of care.",
  trust: "A retained relationship where you are the person who owns the outcome, in wealth, safety, care, or compliance.",
};

const AI_SKILL = "Learn the AI tools showing up in your target field well enough to direct them, and keep the judgment for yourself.";

const RETRAIN = {
  Short: "You can build on work you already know. Add one proof project, a mentor, and any license the new role requires.",
  Moderate: "Plan on a certificate, supervised practice, or a bridge role that lets you learn beside someone established.",
  Substantial: "This path needs focused training, practice hours, and a slower bridge. Treat the first six months as learning, not a leap.",
};

const ADJACENT = {
  healthcare: ["education", "safety", "people"],
  education: ["healthcare", "people", "creative"],
  sales: ["retail", "people", "finance", "service"],
  technology: ["engineering", "office", "finance"],
  legal: ["finance", "people", "safety"],
  trades: ["safety", "retail", "engineering"],
  safety: ["healthcare", "trades", "legal"],
  people: ["sales", "office", "education", "legal"],
  finance: ["sales", "legal", "office", "technology"],
  office: ["people", "finance", "technology", "service"],
  retail: ["sales", "service", "creative", "trades"],
  service: ["retail", "sales", "people", "office"],
  creative: ["sales", "retail", "education"],
  engineering: ["technology", "trades"],
  general: ["office", "sales", "people"],
};

screen(DISCLAIMER, "disclaimer");
screen(EXPOSURE_COPY, "exposure");
screen(EXPOSURE_NOTE, "exposure note");
screen(ARCHETYPES.map((pair) => pair[1]), "archetype");
screen(TRAIT_SKILL, "trait skill");
screen(VENTURES, "venture");
screen(AI_SKILL, "ai skill");
screen(RETRAIN, "retrain");

function clamp(number, low, high) {
  return Math.max(low, Math.min(high, number));
}

function scoreTraits(answers, years, skills) {
  const raw = {};
  const max = {};
  for (const [trait] of TRAITS) {
    raw[trait] = 0;
    max[trait] = 0;
  }
  for (const question of QUESTIONS) {
    const value = answers[question.id];
    for (const [trait, weight] of Object.entries(question.weights)) {
      raw[trait] += value * weight;
      max[trait] += 5 * weight;
    }
  }
  const scores = {};
  for (const [trait] of TRAITS) {
    const pct = max[trait] ? raw[trait] / max[trait] : 0;
    scores[trait] = clamp(Math.round(32 + pct * 66), 32, 98);
  }
  if (years >= 12) {
    scores.leadership = Math.min(98, scores.leadership + 3);
    scores.trust = Math.min(98, scores.trust + 2);
  } else if (years >= 6) {
    scores.leadership = Math.min(98, scores.leadership + 2);
    scores.trust = Math.min(98, scores.trust + 1);
  } else if (years >= 2) {
    scores.leadership = Math.min(98, scores.leadership + 1);
  }
  const bumps = {};
  for (const skill of skills) {
    const trait = SKILL_TRAIT[skill];
    if (!trait) continue;
    bumps[trait] = (bumps[trait] || 0) + 2;
  }
  for (const [trait, bump] of Object.entries(bumps)) {
    scores[trait] = Math.min(98, scores[trait] + Math.min(6, bump));
  }
  return scores;
}

function archetypeFor(scores) {
  const ranked = Object.entries(scores).sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0]));
  const top = ranked.slice(0, 3).map(([trait]) => trait);
  let best = null;
  for (const [pair, name] of ARCHETYPES) {
    if (!pair.every((trait) => top.includes(trait))) continue;
    const sum = scores[pair[0]] + scores[pair[1]];
    if (!best || sum > best.sum) best = { name, sum };
  }
  if (best) return best.name;
  let fallback = { name: "The Human Advantage", sum: -1 };
  for (const [pair, name] of ARCHETYPES) {
    const sum = scores[pair[0]] + scores[pair[1]];
    if (sum > fallback.sum) fallback = { name, sum };
  }
  return fallback.name;
}

function tooClose(current, name) {
  const norm = (value) => value.toLowerCase().replace(/[^a-z0-9 ]/g, " ").replace(/\s+/g, " ").trim();
  const left = norm(current);
  const right = norm(name);
  if (!left || !right) return false;
  if (left === right) return true;
  const phrase = (haystack, needle) => {
    if (needle.length < 4) return false;
    const re = new RegExp("(^| )" + needle.replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + "( |$)");
    return re.test(haystack);
  };
  return phrase(left, right) || phrase(right, left);
}

function matchScore(career, scores, skills, fieldKey) {
  let weighted = 0;
  let sum = 0;
  for (const [trait, weight] of Object.entries(career.weights)) {
    weighted += (scores[trait] || 0) * weight;
    sum += weight;
  }
  let score = sum ? weighted / sum : 0;
  const have = new Set(skills);
  let overlap = 0;
  for (const tag of career.tags) if (have.has(tag)) overlap += 1;
  score += Math.min(9, overlap * 3);
  if (career.fieldAffinity.includes(fieldKey)) score += 5;
  return score;
}

function whyYou(career, scores) {
  const ranked = Object.entries(career.weights)
    .map(([trait, weight]) => ({ trait, value: (scores[trait] || 0) * weight }))
    .sort((a, b) => b.value - a.value || a.trait.localeCompare(b.trait));
  const first = TRAIT_LABELS[ranked[0].trait].toLowerCase();
  const second = TRAIT_LABELS[ranked[1].trait].toLowerCase();
  if (career.kind === "emerging") {
    return "Your " + first + " and " + second + " support a move toward " + career.name + ". You would " + career.edge + ".";
  }
  const advantage = career.advantage.charAt(0).toLowerCase() + career.advantage.slice(1);
  return "Your " + first + " and " + second + " support a move toward " + career.name + ". This work relies on " + advantage + ".";
}

function rankList(list, scores, skills, fieldKey, title, limit) {
  return list
    .filter((career) => !tooClose(title, career.name))
    .map((career) => ({ career, score: matchScore(career, scores, skills, fieldKey) }))
    .sort((a, b) => b.score - a.score || a.career.id - b.career.id)
    .slice(0, limit)
    .map(({ career }) => ({
      name: career.name,
      category: career.category,
      advantage: career.advantage,
      why: whyYou(career, scores),
    }));
}

function transferableSkills(profile, scores) {
  const list = [];
  const push = (name) => {
    if (name && !list.includes(name)) list.push(name);
  };
  for (const name of skillsForTitle(profile.title, profile.fieldKey)) push(name);
  for (const name of profile.skills) push(name);
  for (const [trait, label] of Object.entries(TRAIT_SKILL)) {
    if (scores[trait] >= 78) push(label);
  }
  return list.slice(0, 8);
}

function lowestTraits(scores) {
  return TRAITS
    .map(([trait]) => ({ trait, score: scores[trait] }))
    .sort((a, b) => a.score - b.score || a.trait.localeCompare(b.trait));
}

function article(title) {
  return /^[aeiou]/i.test(title) ? "an" : "a";
}

function adjacent(fieldKey, affinity) {
  const near = new Set(ADJACENT[fieldKey] || []);
  return affinity.some((key) => near.has(key) || (ADJACENT[key] || []).includes(fieldKey));
}

function retrainingFor(fieldKey, career) {
  if (career.fieldAffinity.includes(fieldKey)) {
    return { level: "Short", detail: RETRAIN.Short };
  }
  if (adjacent(fieldKey, career.fieldAffinity)) {
    return { level: "Moderate", detail: RETRAIN.Moderate };
  }
  return { level: "Substantial", detail: RETRAIN.Substantial };
}

function findCareer(name) {
  return EXISTING.concat(EMERGING).find((career) => career.name === name);
}

function buildReport(profile) {
  const scores = scoreTraits(profile.answers, profile.years, profile.skills);
  const archetype = archetypeFor(scores);
  const skills = transferableSkills(profile, scores);
  const existing = rankList(EXISTING, scores, skills, profile.fieldKey, profile.title, 10);
  const emerging = rankList(EMERGING, scores, skills, profile.fieldKey, profile.title, 5);
  const low = lowestTraits(scores).slice(0, 3);
  const develop = low.map((item) => DEVELOP[item.trait]);
  if (!develop.includes(AI_SKILL)) develop.push(AI_SKILL);
  const topExisting = findCareer(existing[0].name);
  const retraining = retrainingFor(profile.fieldKey, topExisting);
  const role = profile.title.toLowerCase();
  const an = article(profile.title);
  const topTrait = TRAIT_LABELS[Object.entries(scores).sort((a, b) => b[1] - a[1])[0][0]];
  const lowestLabel = TRAIT_LABELS[low[0].trait].toLowerCase();
  const plan = {
    d30: [
      "Write a one page account of your work as " + an + " " + role + ", centered on trust, judgment, and relationships.",
      "List five proof points from your experience that a hiring manager cannot get from software.",
      "Talk with three people who do work close to " + existing[0].name + ".",
      "Use one AI tool on a repetitive task in your current role and note what still needs a person.",
    ],
    d90: [
      "Give focused hours to " + lowestLabel + ". " + DEVELOP[low[0].trait],
      "Create one proof aimed at " + existing[0].name + ", such as a case story, a client result, or a supervised project.",
      retraining.detail,
      "Rewrite your resume around human strengths and ask for a stretch assignment or a shadow day.",
    ],
    d180: [
      "Choose " + existing[0].name + " as the primary path, and keep " + emerging[0].name + " as the second horizon.",
      "Apply, pitch, or propose an internal move with a clear point of view and a person who will vouch for you.",
      "Drop or delegate tasks in your current role that do not need your judgment.",
      "Set a review date to decide whether to go deeper in the existing career or toward the emerging one.",
    ],
  };
  const entrepreneurial = [
    VENTURES[low.length ? Object.entries(scores).sort((a, b) => b[1] - a[1])[0][0] : "trust"],
    "A focused offer inspired by " + emerging[0].name + ": one kind of client, one promise, and one way you will prove it.",
  ];
  const outlook = {
    five: "Over the next five years, routine parts of " + role + " work are likely to be assisted by software. " + topTrait + " is the part people will still pay a human to provide.",
    ten: "Over ten years, the sturdier paths look like " + existing[0].name + " and, if you want a newer industry, " + emerging[0].name + ". Both keep a person accountable for trust and judgment.",
  };
  return {
    archetype,
    title: profile.title,
    field: profile.field,
    years: profile.years,
    scores: TRAITS.map(([key, label]) => ({ key, label, score: scores[key] })),
    exposure: {
      level: profile.exposure,
      label: EXPOSURE_LABEL[profile.exposure],
      explanation: profile.note || EXPOSURE_COPY[profile.exposure],
      note: EXPOSURE_NOTE,
    },
    transferable: skills,
    existing,
    emerging,
    develop,
    retraining,
    plan,
    entrepreneurial,
    outlook,
    disclaimer: DISCLAIMER,
  };
}

module.exports = { buildReport, DISCLAIMER, scoreTraits };
