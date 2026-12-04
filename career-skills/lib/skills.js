"use strict";

const { screen } = require("./copycheck");

const SKILLS = [
  { name: "Listening", terms: ["active listening", "listening"] },
  { name: "Counseling", terms: ["counseling", "counselling", "psychotherapy", "therapy"] },
  { name: "Empathy", terms: ["empathy", "compassionate", "bedside manner", "bedside"] },
  { name: "Negotiation", terms: ["negotiation", "negotiating", "mediation", "mediate"] },
  { name: "Sales", terms: ["sales", "business development", "quota", "account management"] },
  { name: "Persuasion", terms: ["persuasion", "influencing", "closing deals"] },
  { name: "Relationships", terms: ["relationship management", "client relationships", "stakeholder", "client success"] },
  { name: "Teaching", terms: ["teaching", "curriculum", "lesson plan", "classroom", "tutoring"] },
  { name: "Childcare", terms: ["childcare", "child care", "nanny", "early childhood"] },
  { name: "Caregiving", terms: ["caregiving", "patient care", "home health", "elderly care", "direct care"] },
  { name: "Leadership", terms: ["leadership", "led a team", "people manager", "supervised", "managing a team"] },
  { name: "Coaching", terms: ["coaching", "mentoring", "mentor"] },
  { name: "Recruiting", terms: ["recruiting", "recruiter", "talent acquisition", "sourcing candidates", "full cycle recruiting", "full-cycle recruiting"] },
  { name: "Hospitality", terms: ["hospitality", "guest services", "front of house"] },
  { name: "Discretion", terms: ["discretion", "confidential", "private clients"] },
  { name: "Style", terms: ["styling", "personal style", "wardrobe"] },
  { name: "Culinary", terms: ["culinary", "chef", "kitchen", "menu development"] },
  { name: "Beauty", terms: ["esthetics", "skincare", "hair styling", "cosmetology"] },
  { name: "Fitness", terms: ["personal training", "fitness", "strength training"] },
  { name: "Advocacy", terms: ["advocacy", "advocate", "litigation support"] },
  { name: "Conflict resolution", terms: ["conflict resolution", "de-escalation", "de escalation", "dispute"] },
  { name: "Public speaking", terms: ["public speaking", "keynote", "presentation"] },
  { name: "Community", terms: ["community engagement", "community outreach", "congregation"] },
  { name: "Fundraising", terms: ["fundraising", "donor", "development officer"] },
  { name: "Safety", terms: ["safety", "emergency response", "first aid", "security operations"] },
  { name: "Physical skill", terms: ["hands on", "hands-on", "manual skill", "trade skills"] },
  { name: "Operations", terms: ["operations", "process improvement", "electronic health records", "ehr", "scheduling"] },
  { name: "Writing", terms: ["copywriting", "copywriter", "content writing", "editing", "editorial"] },
  { name: "Communication", terms: ["communication", "social media", "campaign"] },
  { name: "Analysis", terms: ["analysis", "analytics", "forecast", "research"] },
  { name: "Design", terms: ["graphic design", "visual design", "ux", "user experience"] },
  { name: "Software", terms: ["software", "programming", "javascript", "python", "developer"] },
  { name: "Data", terms: ["data analysis", "sql", "spreadsheet", "excel"] },
  { name: "Customer care", terms: ["customer service", "customer support", "call center", "client support"] },
  { name: "Finance", terms: ["bookkeeping", "accounting", "accounts payable", "accounts receivable", "quickbooks", "payroll", "reconciliation"] },
  { name: "Compliance", terms: ["compliance", "regulatory", "audit", "contracts"] },
  { name: "Project coordination", terms: ["project management", "project coordinator", "cross functional", "cross-functional"] },
  { name: "Training", terms: ["training", "instructional design", "workshops", "onboarding"] },
  { name: "Research", terms: ["research", "investigation", "fact checking", "fact-checking"] },
  { name: "Facilitation", terms: ["facilitation", "facilitator", "workshop facilitation"] },
  { name: "Judgment", terms: ["clinical judgment", "decision making", "decision-making", "triage"] },
  { name: "Trust building", terms: ["trusted advisor", "fiduciary", "client trust"] },
  { name: "Creativity", terms: ["creative direction", "storytelling", "brand"] },
  { name: "Problem solving", terms: ["problem solving", "problem-solving", "troubleshooting"] },
  { name: "Adaptability", terms: ["adaptability", "change management"] },
];

const SKILL_NAMES = SKILLS.map((skill) => skill.name);

const FIELD_SKILLS = {
  office: ["Operations", "Project coordination", "Writing"],
  service: ["Customer care", "Listening", "Conflict resolution"],
  finance: ["Finance", "Analysis", "Trust building"],
  retail: ["Hospitality", "Sales", "Customer care"],
  education: ["Teaching", "Coaching", "Empathy"],
  healthcare: ["Caregiving", "Empathy", "Judgment"],
  technology: ["Software", "Analysis", "Problem solving"],
  sales: ["Sales", "Persuasion", "Relationships"],
  people: ["Recruiting", "Coaching", "Listening"],
  legal: ["Advocacy", "Compliance", "Judgment"],
  trades: ["Physical skill", "Problem solving", "Trust building"],
  safety: ["Safety", "Judgment", "Caregiving"],
  creative: ["Design", "Creativity", "Public speaking"],
  engineering: ["Analysis", "Problem solving", "Project coordination"],
  general: ["Operations", "Judgment", "Relationships"],
};

const TITLE_SKILLS = {
  Bookkeeper: ["Finance", "Analysis", "Operations"],
  Accountant: ["Finance", "Analysis", "Compliance"],
  Teacher: ["Teaching", "Coaching", "Empathy"],
  "Elementary school teacher": ["Teaching", "Childcare", "Empathy"],
  "High school teacher": ["Teaching", "Coaching", "Leadership"],
  Nurse: ["Caregiving", "Empathy", "Judgment"],
  "Registered nurse": ["Caregiving", "Empathy", "Judgment"],
  "Licensed practical nurse": ["Caregiving", "Empathy", "Operations"],
  "Software developer": ["Software", "Problem solving", "Analysis"],
  "Software engineer": ["Software", "Problem solving", "Analysis"],
  Recruiter: ["Recruiting", "Listening", "Relationships"],
  Paralegal: ["Compliance", "Writing", "Research"],
  "Sales representative": ["Sales", "Persuasion", "Relationships"],
  "Customer service representative": ["Customer care", "Listening", "Conflict resolution"],
  "Truck driver": ["Safety", "Operations", "Trust building"],
  "Marketing coordinator": ["Communication", "Writing", "Project coordination"],
  "Marketing manager": ["Creativity", "Leadership", "Communication"],
  Chef: ["Culinary", "Creativity", "Operations"],
  "Real estate agent": ["Sales", "Negotiation", "Relationships"],
  "Social worker": ["Advocacy", "Empathy", "Judgment"],
  "Project manager": ["Project coordination", "Leadership", "Communication"],
  Attorney: ["Advocacy", "Negotiation", "Judgment"],
  "Financial advisor": ["Finance", "Trust building", "Relationships"],
  "Human resources manager": ["Leadership", "Coaching", "Conflict resolution"],
  "HR manager": ["Leadership", "Coaching", "Conflict resolution"],
};

function escapeRegExp(value) {
  return value.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function hasTerm(text, term) {
  const needle = term.toLowerCase();
  if (needle.includes(" ")) return text.toLowerCase().includes(needle);
  const re = new RegExp("\\b" + escapeRegExp(needle) + "\\b", "i");
  return re.test(text);
}

function detectSkills(text) {
  const found = [];
  for (const skill of SKILLS) {
    if (skill.terms.some((term) => hasTerm(text, term))) found.push(skill.name);
    if (found.length >= 12) break;
  }
  return found;
}

function skillsForTitle(title, fieldKey) {
  if (title && TITLE_SKILLS[title]) return TITLE_SKILLS[title].slice();
  return (FIELD_SKILLS[fieldKey] || FIELD_SKILLS.general).slice();
}

screen(SKILL_NAMES, "skill name");
screen(FIELD_SKILLS, "field skills");
screen(TITLE_SKILLS, "title skills");

module.exports = {
  SKILLS,
  SKILL_NAMES,
  FIELD_SKILLS,
  TITLE_SKILLS,
  detectSkills,
  skillsForTitle,
};
