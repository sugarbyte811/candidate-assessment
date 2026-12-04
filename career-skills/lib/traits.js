"use strict";

const { screen } = require("./copycheck");

const TRAITS = [
  ["persuasion", "Persuasion"],
  ["social", "Social intelligence"],
  ["entrepreneurial", "Entrepreneurial adaptability"],
  ["leadership", "Leadership"],
  ["discernment", "Human discernment"],
  ["emotional", "Emotional intelligence"],
  ["technical", "Technical adaptability"],
  ["handsOn", "Hands on presence"],
  ["trust", "Trust and accountability"],
];

const TRAIT_LABELS = Object.fromEntries(TRAITS);

const DEVELOP = {
  persuasion: "Practice consultative conversations where the other person leaves with a decision they trust.",
  social: "Spend more time in live conversations with stakeholders and notice what changes their stance.",
  entrepreneurial: "Ship one small offer or process change and learn from how people respond.",
  leadership: "Take ownership of a group outcome and write down how you will decide.",
  discernment: "Before you advise someone, write two things they have not said yet.",
  emotional: "In a tense moment, name the feeling, then return to the shared goal.",
  technical: "Use one AI tool on a real task each week and check the result yourself.",
  handsOn: "Put more of your best work in the room with the person you serve.",
  trust: "Close every commitment with a clear owner, a date, and a follow up note.",
};

screen(Object.values(TRAIT_LABELS), "trait label");
screen(DEVELOP, "develop");

module.exports = { TRAITS, TRAIT_LABELS, DEVELOP };
