"use strict";

const { screen } = require("./copycheck");

function nudge(weights, index) {
  const keys = Object.keys(weights);
  const key = keys[index % keys.length];
  return Object.assign({}, weights, { [key]: weights[key] + 0.05 });
}

const EXISTING_GROUPS = [
  {
    name: "Psychology, emotional support and relationships",
    advantage: "Emotional intimacy, vulnerability, empathy and personal trust",
    weights: { emotional: 0.28, discernment: 0.22, trust: 0.16, social: 0.16, handsOn: 0.08, leadership: 0.06, persuasion: 0.04 },
    fieldAffinity: ["healthcare", "education", "people", "safety"],
    careers: [
      ["Psychotherapist", ["Counseling", "Listening", "Empathy"]],
      ["Marriage counselor", ["Counseling", "Conflict resolution", "Empathy"]],
      ["Child psychologist", ["Counseling", "Childcare", "Judgment"]],
      ["Family therapist", ["Counseling", "Facilitation", "Empathy"]],
      ["Grief counselor", ["Counseling", "Empathy", "Listening"]],
      ["Addiction counselor", ["Counseling", "Trust building", "Judgment"]],
      ["Trauma therapist", ["Counseling", "Empathy", "Discretion"]],
      ["Professional matchmaker", ["Relationships", "Discernment", "Discretion"]],
      ["Relationship coach", ["Coaching", "Empathy", "Relationships"]],
      ["Crisis intervention specialist", ["Judgment", "Conflict resolution", "Empathy"]],
    ],
  },
  {
    name: "Healthcare and physical rehabilitation",
    advantage: "Physical contact, clinical judgment, reassurance and patient responsibility",
    weights: { handsOn: 0.26, trust: 0.2, emotional: 0.18, discernment: 0.14, technical: 0.1, social: 0.08, leadership: 0.04 },
    fieldAffinity: ["healthcare", "safety", "education"],
    careers: [
      ["Registered nurse", ["Caregiving", "Judgment", "Empathy"]],
      ["Physical therapist", ["Caregiving", "Physical skill", "Coaching"]],
      ["Occupational therapist", ["Caregiving", "Problem solving", "Coaching"]],
      ["Chiropractor", ["Physical skill", "Judgment", "Trust building"]],
      ["Dentist", ["Physical skill", "Judgment", "Trust building"]],
      ["Dental hygienist", ["Caregiving", "Physical skill", "Communication"]],
      ["Midwife", ["Caregiving", "Judgment", "Empathy"]],
      ["Doula", ["Caregiving", "Empathy", "Advocacy"]],
      ["Hospice nurse", ["Caregiving", "Empathy", "Discretion"]],
      ["Speech language pathologist", ["Caregiving", "Teaching", "Listening"]],
    ],
  },
  {
    name: "Children, parenting and education",
    advantage: "Attachment, developmental guidance, supervision and behavioral understanding",
    weights: { emotional: 0.22, social: 0.18, trust: 0.16, leadership: 0.14, discernment: 0.12, handsOn: 0.12, persuasion: 0.06 },
    fieldAffinity: ["education", "healthcare", "safety"],
    careers: [
      ["Private nanny", ["Childcare", "Caregiving", "Trust building"]],
      ["Preschool teacher", ["Teaching", "Childcare", "Empathy"]],
      ["Kindergarten teacher", ["Teaching", "Childcare", "Leadership"]],
      ["Special education teacher", ["Teaching", "Empathy", "Judgment"]],
      ["Child behavioral specialist", ["Childcare", "Judgment", "Coaching"]],
      ["School counselor", ["Counseling", "Teaching", "Listening"]],
      ["Youth mentor", ["Coaching", "Empathy", "Leadership"]],
      ["Parenting coach", ["Coaching", "Teaching", "Empathy"]],
      ["Child life specialist", ["Childcare", "Empathy", "Creativity"]],
      ["Early intervention specialist", ["Childcare", "Judgment", "Teaching"]],
    ],
  },
  {
    name: "High ticket sales and relationship management",
    advantage: "Persuasion, negotiation, reputation and long term relationship building",
    weights: { persuasion: 0.3, social: 0.22, entrepreneurial: 0.16, discernment: 0.12, trust: 0.1, leadership: 0.1 },
    fieldAffinity: ["sales", "finance", "retail", "people"],
    careers: [
      ["Luxury real estate agent", ["Sales", "Negotiation", "Relationships"]],
      ["Yacht broker", ["Sales", "Negotiation", "Discretion"]],
      ["Private aviation broker", ["Sales", "Relationships", "Discretion"]],
      ["Luxury automotive sales consultant", ["Sales", "Persuasion", "Hospitality"]],
      ["Enterprise sales executive", ["Sales", "Negotiation", "Leadership"]],
      ["Business development director", ["Sales", "Relationships", "Leadership"]],
      ["Commercial real estate broker", ["Sales", "Negotiation", "Analysis"]],
      ["Private wealth relationship manager", ["Finance", "Trust building", "Relationships"]],
      ["Business acquisition broker", ["Negotiation", "Analysis", "Sales"]],
      ["Strategic partnership director", ["Relationships", "Negotiation", "Leadership"]],
    ],
  },
  {
    name: "Recruiting, leadership and human development",
    advantage: "Reading people, motivating teams, navigating personalities and exercising judgment",
    weights: { discernment: 0.22, leadership: 0.2, social: 0.18, persuasion: 0.16, emotional: 0.12, trust: 0.12 },
    fieldAffinity: ["people", "sales", "office", "education"],
    careers: [
      ["Executive headhunter", ["Recruiting", "Discernment", "Relationships"]],
      ["Executive coach", ["Coaching", "Leadership", "Discernment"]],
      ["Leadership development consultant", ["Leadership", "Training", "Facilitation"]],
      ["Organizational development consultant", ["Facilitation", "Analysis", "Leadership"]],
      ["Employee relations specialist", ["Conflict resolution", "Listening", "Compliance"]],
      ["Career transition coach", ["Coaching", "Empathy", "Recruiting"]],
      ["Corporate retreat facilitator", ["Facilitation", "Leadership", "Public speaking"]],
      ["Workplace conflict mediator", ["Conflict resolution", "Listening", "Judgment"]],
      ["Outplacement counselor", ["Coaching", "Empathy", "Recruiting"]],
      ["Chief people officer", ["Leadership", "Judgment", "Trust building"]],
    ],
  },
  {
    name: "Luxury lifestyle and personalized services",
    advantage: "Discretion, exclusivity, personal taste and exceptional hospitality",
    weights: { social: 0.22, trust: 0.2, discernment: 0.16, persuasion: 0.14, handsOn: 0.12, emotional: 0.1, entrepreneurial: 0.06 },
    fieldAffinity: ["retail", "sales", "service", "creative"],
    careers: [
      ["Private household manager", ["Operations", "Discretion", "Leadership"]],
      ["Luxury concierge", ["Hospitality", "Relationships", "Problem solving"]],
      ["Personal stylist", ["Style", "Discretion", "Relationships"]],
      ["Private chef", ["Culinary", "Discretion", "Creativity"]],
      ["Luxury wedding planner", ["Project coordination", "Hospitality", "Creativity"]],
      ["Private estate manager", ["Operations", "Discretion", "Trust building"]],
      ["Luxury travel advisor", ["Hospitality", "Relationships", "Sales"]],
      ["Private club membership director", ["Relationships", "Sales", "Hospitality"]],
      ["VIP guest relations manager", ["Hospitality", "Discretion", "Conflict resolution"]],
      ["Private event producer", ["Project coordination", "Creativity", "Leadership"]],
    ],
  },
  {
    name: "Beauty, wellness and physical performance",
    advantage: "Physical touch, individualized attention and personal transformation",
    weights: { handsOn: 0.32, emotional: 0.16, social: 0.14, trust: 0.12, entrepreneurial: 0.1, persuasion: 0.08, technical: 0.08 },
    fieldAffinity: ["retail", "healthcare", "creative", "trades"],
    careers: [
      ["Hair stylist", ["Beauty", "Relationships", "Physical skill"]],
      ["Barber", ["Beauty", "Relationships", "Physical skill"]],
      ["Esthetician", ["Beauty", "Caregiving", "Physical skill"]],
      ["Massage therapist", ["Physical skill", "Empathy", "Caregiving"]],
      ["Personal trainer", ["Fitness", "Coaching", "Physical skill"]],
      ["Pilates instructor", ["Fitness", "Teaching", "Physical skill"]],
      ["Yoga instructor", ["Fitness", "Teaching", "Empathy"]],
      ["Cosmetic injector", ["Beauty", "Judgment", "Trust building"]],
      ["Permanent makeup artist", ["Beauty", "Physical skill", "Style"]],
      ["Athletic performance coach", ["Fitness", "Coaching", "Leadership"]],
    ],
  },
  {
    name: "Law, negotiation and advocacy",
    advantage: "Representation, ethical accountability, conflict resolution and high stakes decisions",
    weights: { discernment: 0.24, trust: 0.22, persuasion: 0.18, leadership: 0.12, emotional: 0.1, social: 0.08, technical: 0.06 },
    fieldAffinity: ["legal", "people", "finance", "safety"],
    careers: [
      ["Trial attorney", ["Advocacy", "Public speaking", "Judgment"]],
      ["Family law attorney", ["Advocacy", "Empathy", "Negotiation"]],
      ["Criminal defense attorney", ["Advocacy", "Judgment", "Trust building"]],
      ["Divorce mediator", ["Negotiation", "Conflict resolution", "Empathy"]],
      ["Labor relations negotiator", ["Negotiation", "Conflict resolution", "Leadership"]],
      ["Victim advocate", ["Advocacy", "Empathy", "Listening"]],
      ["Child welfare advocate", ["Advocacy", "Childcare", "Judgment"]],
      ["Diplomat", ["Negotiation", "Discretion", "Relationships"]],
      ["Court appointed guardian", ["Advocacy", "Judgment", "Trust building"]],
      ["Crisis negotiator", ["Negotiation", "Judgment", "Conflict resolution"]],
    ],
  },
  {
    name: "Community, entertainment and spiritual services",
    advantage: "Belonging, shared experiences, authentic presence and community",
    weights: { social: 0.24, emotional: 0.2, persuasion: 0.16, leadership: 0.14, trust: 0.12, handsOn: 0.08, entrepreneurial: 0.06 },
    fieldAffinity: ["education", "safety", "creative", "people", "sales"],
    careers: [
      ["Pastor", ["Community", "Public speaking", "Empathy"]],
      ["Chaplain", ["Empathy", "Listening", "Discretion"]],
      ["Spiritual retreat facilitator", ["Facilitation", "Empathy", "Hospitality"]],
      ["Funeral director", ["Discretion", "Empathy", "Operations"]],
      ["Wedding officiant", ["Public speaking", "Hospitality", "Empathy"]],
      ["Motivational speaker", ["Public speaking", "Persuasion", "Leadership"]],
      ["Live event host", ["Public speaking", "Hospitality", "Creativity"]],
      ["Stand up comedian", ["Public speaking", "Creativity", "Social judgment"]],
      ["Community engagement director", ["Community", "Leadership", "Relationships"]],
      ["Nonprofit fundraising director", ["Fundraising", "Persuasion", "Relationships"]],
    ],
  },
  {
    name: "Personal care, protection and human safety",
    advantage: "Physical presence, protection, situational awareness and responsibility for others",
    weights: { handsOn: 0.26, trust: 0.24, emotional: 0.14, discernment: 0.12, leadership: 0.1, social: 0.08, technical: 0.06 },
    fieldAffinity: ["healthcare", "safety", "trades", "service"],
    careers: [
      ["Executive protection specialist", ["Safety", "Judgment", "Discretion"]],
      ["Firefighter", ["Safety", "Physical skill", "Teamwork"]],
      ["Paramedic", ["Safety", "Judgment", "Caregiving"]],
      ["Search and rescue specialist", ["Safety", "Physical skill", "Judgment"]],
      ["Elderly companion", ["Caregiving", "Empathy", "Listening"]],
      ["Home health aide", ["Caregiving", "Physical skill", "Trust building"]],
      ["Disability support specialist", ["Caregiving", "Advocacy", "Empathy"]],
      ["Professional dog trainer", ["Coaching", "Physical skill", "Patience"]],
      ["Equine assisted therapist", ["Caregiving", "Physical skill", "Empathy"]],
      ["Emergency response coordinator", ["Safety", "Leadership", "Operations"]],
    ],
  },
];

const EMERGING_GROUPS = [
  {
    name: "Human and AI workforce management",
    advantage: "Directing a mixed human and AI workforce with accountability for both",
    weights: { leadership: 0.24, technical: 0.2, discernment: 0.16, social: 0.14, trust: 0.12, entrepreneurial: 0.08, persuasion: 0.06 },
    fieldAffinity: ["technology", "people", "office", "engineering", "general"],
    careers: [
      ["AI Workforce Director", ["Leadership", "Judgment", "Operations"], "direct how people and AI agents share the work"],
      ["AI Agent Recruiter", ["Recruiting", "Judgment", "Analysis"], "evaluate and choose AI agents for real business functions"],
      ["AI Employee Performance Manager", ["Analysis", "Leadership", "Judgment"], "measure whether automated work is reliable and worth the cost"],
      ["Human and AI Team Coordinator", ["Project coordination", "Leadership", "Communication"], "assign responsibilities between people and machines"],
      ["AI Workforce Architect", ["Operations", "Analysis", "Leadership"], "design how a company is organized around automation"],
      ["AI Agent Onboarding Specialist", ["Training", "Operations", "Communication"], "bring new AI agents into a working team"],
      ["AI Delegation Consultant", ["Coaching", "Judgment", "Leadership"], "teach leaders what to automate and what to keep human"],
      ["AI Department Supervisor", ["Leadership", "Operations", "Judgment"], "oversee teams of specialized AI agents"],
      ["Human and AI Conflict Resolution Specialist", ["Conflict resolution", "Listening", "Judgment"], "resolve friction between employees and automated systems"],
      ["Chief Human Value Officer", ["Leadership", "Judgment", "Trust building"], "protect the work that only people should own"],
    ],
  },
  {
    name: "AI career transition and human potential",
    advantage: "Helping people reinvent work as old paths narrow",
    weights: { emotional: 0.2, discernment: 0.18, social: 0.16, persuasion: 0.14, entrepreneurial: 0.12, leadership: 0.1, technical: 0.1 },
    fieldAffinity: ["people", "education", "sales", "service", "general"],
    careers: [
      ["AI Displacement Career Coach", ["Coaching", "Empathy", "Recruiting"], "help people move into new work after a role changes"],
      ["Human Skills Assessment Specialist", ["Coaching", "Discernment", "Training"], "identify strengths that complement or resist automation"],
      ["Career Longevity Strategist", ["Analysis", "Coaching", "Judgment"], "evaluate how exposed a career is over a long horizon"],
      ["AI Era Talent Strategist", ["Recruiting", "Leadership", "Analysis"], "help companies hire for human skills that matter now"],
      ["Human Potential Architect", ["Coaching", "Leadership", "Creativity"], "design a personal plan for the next chapter of work"],
      ["AI Reskilling Concierge", ["Training", "Coaching", "Operations"], "build a practical learning path for one person"],
      ["Automation Impact Counselor", ["Counseling", "Empathy", "Listening"], "help people navigate the emotional impact of career change"],
      ["Human and AI Compatibility Specialist", ["Coaching", "Analysis", "Training"], "match employees with AI tools and ways of working"],
      ["Future Occupation Analyst", ["Research", "Analysis", "Judgment"], "spot emerging professions before they are widely named"],
      ["Career Reinvention Program Director", ["Leadership", "Training", "Operations"], "run programs that help many people change careers"],
    ],
  },
  {
    name: "AI personality, identity and emotional experience",
    advantage: "Shaping how artificial systems feel to a human being",
    weights: { emotional: 0.22, social: 0.18, discernment: 0.16, technical: 0.16, persuasion: 0.12, entrepreneurial: 0.1, trust: 0.06 },
    fieldAffinity: ["creative", "technology", "healthcare", "sales"],
    careers: [
      ["AI Personality Designer", ["Creativity", "Communication", "Design"], "shape how an AI speaks and feels to people"],
      ["AI Emotional Intelligence Trainer", ["Empathy", "Training", "Judgment"], "improve how carefully an AI responds in sensitive moments"],
      ["AI Companion Safety Consultant", ["Judgment", "Empathy", "Compliance"], "set safeguards for people who may be emotionally vulnerable"],
      ["Digital Identity Architect", ["Design", "Discretion", "Creativity"], "create a digital representative that still feels personal"],
      ["AI Voice Personality Director", ["Creativity", "Communication", "Public speaking"], "direct the tone and voice of a conversational product"],
      ["AI Behavioral Psychologist", ["Research", "Counseling", "Analysis"], "study how people react to artificial personalities"],
      ["Synthetic Persona Consultant", ["Creativity", "Sales", "Design"], "design AI characters that represent a brand"],
      ["AI Relationship Boundary Specialist", ["Counseling", "Judgment", "Ethics"], "set healthy limits for relationships between people and AI"],
      ["AI Memory Curator", ["Discretion", "Operations", "Judgment"], "organize personal memories an AI is allowed to keep"],
      ["Digital Legacy Architect", ["Discretion", "Empathy", "Design"], "care for consent based archives and memorial experiences"],
    ],
  },
  {
    name: "AI trust, safety and authenticity",
    advantage: "Verifying what is real and who is responsible",
    weights: { trust: 0.26, discernment: 0.22, technical: 0.16, leadership: 0.12, emotional: 0.1, social: 0.08, persuasion: 0.06 },
    fieldAffinity: ["legal", "technology", "finance", "safety"],
    careers: [
      ["Human Authenticity Auditor", ["Research", "Judgment", "Compliance"], "verify that work and interactions are genuinely human"],
      ["Deepfake Investigation Specialist", ["Research", "Analysis", "Judgment"], "investigate manipulated media and impersonation"],
      ["AI Reputation Protection Consultant", ["Advocacy", "Relationships", "Discretion"], "protect people from reputational harm caused by generated content"],
      ["AI Consent Manager", ["Compliance", "Discretion", "Operations"], "manage permission for personal data, voice, and likeness"],
      ["AI Ethics Mediator", ["Conflict resolution", "Judgment", "Listening"], "resolve ethical disputes that involve automated decisions"],
      ["AI Decision Accountability Officer", ["Leadership", "Compliance", "Trust building"], "make sure a person owns consequential AI decisions"],
      ["Digital Likeness Licensing Agent", ["Negotiation", "Advocacy", "Sales"], "negotiate authorized commercial use of a person's likeness"],
      ["AI Bias Investigator", ["Research", "Judgment", "Advocacy"], "investigate unfair or discriminatory automated outcomes"],
      ["AI Incident Response Manager", ["Safety", "Leadership", "Operations"], "coordinate the response when an autonomous system causes harm"],
      ["AI Transparency Certification Specialist", ["Compliance", "Analysis", "Trust building"], "check whether a business is honest about how it uses AI"],
    ],
  },
  {
    name: "AI business development and implementation",
    advantage: "Making AI useful to businesses without making the owner into a technologist",
    weights: { entrepreneurial: 0.24, persuasion: 0.18, technical: 0.16, social: 0.14, leadership: 0.12, discernment: 0.1, trust: 0.06 },
    fieldAffinity: ["sales", "technology", "finance", "general"],
    careers: [
      ["Personal AI Concierge", ["Operations", "Relationships", "Training"], "build and maintain AI systems for a person or a family"],
      ["AI Business Transformation Broker", ["Sales", "Judgment", "Relationships"], "connect businesses with automation providers they can trust"],
      ["AI Franchise Consultant", ["Sales", "Coaching", "Entrepreneurship"], "help entrepreneurs establish AI powered franchise businesses"],
      ["Autonomous Business Manager", ["Operations", "Leadership", "Judgment"], "oversee a business operated largely by AI agents"],
      ["AI Revenue Optimization Strategist", ["Analysis", "Sales", "Strategy"], "find revenue opportunities that come from using AI well"],
      ["AI Agent Marketplace Curator", ["Judgment", "Sales", "Research"], "evaluate and organize specialized AI agents for customers"],
      ["AI Implementation Negotiator", ["Negotiation", "Sales", "Compliance"], "negotiate AI contracts and the terms of a rollout"],
      ["AI to AI Commerce Manager", ["Operations", "Analysis", "Negotiation"], "oversee transactions conducted between autonomous agents"],
      ["AI Subscription Portfolio Manager", ["Finance", "Operations", "Analysis"], "manage an organization's AI tools, costs, and subscriptions"],
      ["AI Microbusiness Incubator Director", ["Coaching", "Leadership", "Sales"], "help people launch and grow small AI powered companies"],
    ],
  },
];

function expand(groups, kind, startId) {
  const out = [];
  let id = startId;
  for (const group of groups) {
    group.careers.forEach((row, index) => {
      const [name, tags, edge] = row;
      out.push({
        id,
        kind,
        name,
        category: group.name,
        advantage: group.advantage,
        edge: edge || null,
        tags,
        weights: nudge(group.weights, index),
        fieldAffinity: group.fieldAffinity,
      });
      id += 1;
    });
  }
  return out;
}

const EXISTING = expand(EXISTING_GROUPS, "existing", 1);
const EMERGING = expand(EMERGING_GROUPS, "emerging", 101);

if (EXISTING.length !== 100) throw new Error("Expected 100 existing careers, got " + EXISTING.length);
if (EMERGING.length !== 50) throw new Error("Expected 50 emerging careers, got " + EMERGING.length);

for (const career of EXISTING.concat(EMERGING)) {
  screen([career.name, career.category, career.advantage, career.edge, career.tags], career.name);
}

module.exports = { EXISTING, EMERGING };
