"use strict";

const { screen } = require("./copycheck");

const SCALE = ["Rarely", "Sometimes", "Often", "Very often", "Almost always"];

const QUESTIONS = [
  {
    id: "q1",
    weights: { persuasion: 1, social: 0.25 },
    prompt: {
      default: "Someone is interested but hesitant. How naturally do you help them reach a decision they trust?",
      sales: "A buyer likes the offer and still hesitates. How naturally do you guide them to a decision they trust?",
      healthcare: "A patient is unsure about a recommendation. How naturally do you help them understand and choose?",
      education: "A student or parent is unsure what to do next. How naturally do you help them commit to a useful step?",
      trades: "A customer is unsure about the work or the price. How naturally do you explain the choice so they can decide?",
      technology: "A teammate doubts a plan. How naturally do you make the case without talking past them?",
      legal: "A client is torn about a hard choice. How naturally do you lay out the path so they can decide?",
      finance: "A client understands the numbers and still feels stuck. How naturally do you help them choose?",
      people: "A hiring manager is undecided between people. How naturally do you help them see the right fit?",
      office: "A colleague is stuck between options. How naturally do you help them pick a path and move?",
      service: "A frustrated customer wants a fix. How naturally do you guide the conversation to a resolution they accept?",
      retail: "A guest is browsing and unsure. How naturally do you help them leave with a choice they feel good about?",
      creative: "A client likes the direction and still will not commit. How naturally do you help them decide?",
      safety: "Someone in your care is resisting a necessary step. How naturally do you bring them with you?",
      engineering: "Stakeholders disagree on a choice. How naturally do you frame the decision so the group can move?",
      general: "Someone is interested but hesitant. How naturally do you help them reach a decision they trust?",
    },
  },
  {
    id: "q2",
    weights: { social: 1, discernment: 0.35 },
    prompt: {
      default: "You walk into a room of people you do not know well. How quickly do you sense the mood and adjust how you show up?",
      sales: "You meet a new client for the first time. How quickly do you sense what they need the conversation to be?",
      healthcare: "You meet a patient or a family for the first time. How quickly do you sense what they need from you in that room?",
      education: "You meet a new class or a new parent. How quickly do you sense the room and adjust?",
      technology: "You join a meeting already in progress. How quickly do you read the room and find a useful way in?",
    },
  },
  {
    id: "q3",
    weights: { entrepreneurial: 1, technical: 0.3 },
    prompt: {
      default: "Your usual way of working stops being available. How readily do you build a new plan and test it?",
      trades: "The usual approach on a job stops working. How readily do you rebuild the plan and test the next step?",
      technology: "A tool or a process you rely on goes away. How readily do you rebuild the workflow and test it?",
      sales: "A market or a buyer changes under you. How readily do you reshape the offer and try again?",
    },
  },
  {
    id: "q4",
    weights: { leadership: 1, trust: 0.35 },
    prompt: {
      default: "A group is stalled and the clock is running. How often do people look to you to set direction and keep the promise?",
      education: "A class or a team of learners loses focus. How often do you reset the room and carry the outcome?",
      healthcare: "A care team is unsure who owns the next step. How often do you step in, decide, and stay accountable?",
      trades: "A job is behind and people are waiting. How often do you set the order of work and own the result?",
      sales: "A deal team is scattered. How often do you pull it together and stand behind the outcome?",
      technology: "A project is drifting. How often do you name the decision, assign owners, and follow through?",
      people: "A team is avoiding a hard people decision. How often do you name it and stay with the result?",
    },
  },
  {
    id: "q5",
    weights: { discernment: 1, emotional: 0.35 },
    prompt: {
      default: "How often do you notice what someone is not saying, and change your approach because of it?",
      healthcare: "How often do you notice what a patient is not saying, and change how you care for them because of it?",
      sales: "How often do you notice the concern a buyer has not voiced, and change the conversation because of it?",
      legal: "How often do you notice what a client is holding back, and change your counsel because of it?",
      people: "How often do you notice what a candidate or a colleague is not saying, and change your read because of it?",
    },
  },
  {
    id: "q6",
    weights: { emotional: 1, social: 0.3 },
    prompt: {
      default: "Someone across from you is frustrated or afraid. How well do you steady the moment without losing the point of the conversation?",
      healthcare: "A patient or family member is overwhelmed. How well do you steady them and still give clear guidance?",
      service: "A customer is upset. How well do you lower the temperature and still solve the problem?",
      education: "A learner is discouraged. How well do you restore confidence without watering down the standard?",
      legal: "A client is angry or scared. How well do you acknowledge that and keep the matter on track?",
      safety: "Someone is frightened in a tense moment. How well do you steady them and still do what the moment requires?",
    },
  },
  {
    id: "q7",
    weights: { technical: 1, entrepreneurial: 0.25 },
    prompt: {
      default: "A new tool could take a repetitive part of your work. How comfortably do you learn it and use it on real work within a week?",
      trades: "A new tool or machine could take a repetitive part of the job. How comfortably do you learn it and use it on real work within a week?",
      healthcare: "A new system could take a repetitive part of the charting or the handoff. How comfortably do you learn it and use it within a week?",
      creative: "A new tool could draft a first version of your work. How comfortably do you learn it, then make the result yours?",
    },
  },
  {
    id: "q8",
    weights: { handsOn: 1, trust: 0.25 },
    prompt: {
      default: "How much of your best work depends on being physically present with a person, a place, or a craft?",
      healthcare: "How much of your best care happens in the room, with your own hands and attention?",
      trades: "How much of the value you deliver is the work you physically do, not a document about it?",
      education: "How much of your impact comes from being in the room with learners, not from materials alone?",
      retail: "How much of your best service happens face to face, in the moment?",
      safety: "How much of your value is simply being the person on the scene, present and responsible?",
      creative: "How much of your best work depends on your hands, your eye, and being there while it is made?",
    },
  },
  {
    id: "q9",
    weights: { trust: 1, leadership: 0.3 },
    prompt: {
      default: "When something goes wrong, how readily do you own the outcome in front of the people affected, and make it right?",
      finance: "When the numbers or the advice go wrong, how readily do you own it in front of the client and make it right?",
      healthcare: "When care does not go as planned, how readily do you own it with the patient and make the next step clear?",
      trades: "When a job misses the mark, how readily do you own it with the customer and make it right?",
      legal: "When a matter takes a bad turn, how readily do you own the update with the client and take the next responsible step?",
    },
  },
  {
    id: "q10",
    weights: { persuasion: 0.55, leadership: 0.45, entrepreneurial: 0.4 },
    prompt: {
      default: "You see a better way for your team or your clients. How ready are you to propose it, bring people with you, and adapt if the first version fails?",
      sales: "You see a better offer or a better way to serve a client. How ready are you to pitch it, earn the yes, and adjust if it misses?",
      healthcare: "You see a better way to care for people. How ready are you to propose it, win the team, and adjust in practice?",
      technology: "You see a better product or process. How ready are you to make the case, lead the change, and revise it in the real world?",
      education: "You see a better way to help people learn. How ready are you to propose it, bring others with you, and revise it after you try?",
      people: "You see a better way to hire or to lead. How ready are you to propose it, earn support, and adjust if the first version fails?",
    },
  },
];

if (QUESTIONS.length !== 10) {
  throw new Error("Expected 10 questions, got " + QUESTIONS.length);
}

for (const question of QUESTIONS) {
  screen(Object.values(question.prompt), question.id);
  screen(SCALE, question.id + " scale");
}

function promptFor(question, fieldKey) {
  return question.prompt[fieldKey] || question.prompt.default;
}

module.exports = { QUESTIONS, SCALE, promptFor };
