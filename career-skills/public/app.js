"use strict";

const state = {
  jobs: [],
  questions: [],
  scale: ["Rarely", "Sometimes", "Often", "Very often", "Almost always"],
  disclaimer: "Illustrative guidance only. Not a validated psychological assessment or a prediction.",
  profile: blankProfile(),
  answers: {},
  step: 0,
  notice: "",
};

function blankProfile() {
  return {
    titleId: "",
    title: "",
    other: false,
    field: "",
    fieldKey: "general",
    years: "",
    source: "dropdown",
    skills: [],
  };
}

function esc(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[ch]));
}

function mount(html) {
  document.getElementById("app").innerHTML = html;
  window.scrollTo(0, 0);
}

function header(meta, pct) {
  return (
    '<div class="sticky-header"><div class="sticky-header-inner"><div class="sticky-header-row">' +
    '<div class="brand-tag">Mabonx</div><div class="header-meta">' + esc(meta) + "</div></div>" +
    '<div class="progress-bar-wrap" aria-hidden="true"><div class="progress-bar-fill" style="width:' + pct + '%"></div></div>' +
    "</div></div>"
  );
}

function yearsLabel(years) {
  if (years === 0) return "Just starting";
  if (years === 1) return "1 year";
  return years + " years";
}

async function boot() {
  try {
    const res = await fetch("/api/bootstrap");
    if (!res.ok) throw new Error("boot");
    const data = await res.json();
    state.jobs = data.jobs || [];
    state.questions = data.questions || [];
    state.scale = data.scale || state.scale;
    state.disclaimer = data.disclaimer || state.disclaimer;
    showIntro();
  } catch (err) {
    mount(
      '<div class="screen-full"><div class="inner"><div class="intro-brand">Mabonx</div>' +
      '<h1 class="intro-headline">Future Human Index</h1>' +
      '<p class="intro-desc">The assessment could not load. Refresh the page to try again.</p></div></div>'
    );
  }
}

function showIntro() {
  mount(
    '<div class="screen-full"><div class="inner">' +
    '<div class="intro-brand">Mabonx</div>' +
    '<div class="house-line">Palm Beach Placements</div>' +
    '<h1 class="intro-headline">Future Human Index</h1>' +
    '<p class="intro-desc">Software is making routine work cheaper. The qualities that make you trusted are not. This index reads your human strengths and points toward careers that still need a person.</p>' +
    '<div class="intro-meta"><span class="intro-meta-item">10 questions</span><span class="intro-meta-item">About 6 minutes</span><span class="intro-meta-item">Resume files are not kept</span></div>' +
    '<div class="intro-receives"><div class="intro-receives-title">Your report includes</div><ul class="intro-receives-list">' +
    "<li>Trait scores that name your human edge</li>" +
    "<li>Automation exposure for your current role</li>" +
    "<li>Ten durable careers and five emerging paths</li>" +
    "<li>A 30, 90 and 180 day transition plan</li>" +
    "</ul></div>" +
    '<div class="intro-actions">' +
    '<button class="btn-gold" id="start-role" type="button">Start with my current role</button>' +
    '<button class="btn-ghost-light" id="start-resume" type="button">Start from a resume</button>' +
    "</div>" +
    '<p class="intro-disclaimer">' + esc(state.disclaimer) + "</p>" +
    "</div></div>"
  );
  document.getElementById("start-role").onclick = () => {
    state.profile = blankProfile();
    state.profile.source = "dropdown";
    state.answers = {};
    state.notice = "";
    showRole();
  };
  document.getElementById("start-resume").onclick = () => {
    state.profile = blankProfile();
    state.profile.source = "resume";
    state.answers = {};
    state.notice = "";
    showUpload();
  };
}

function showRole() {
  mount(
    '<div class="screen-content">' + header("Your role", 8) +
    '<div class="content-wrap"><div class="card">' +
    '<h1 class="form-title">What do you do now?</h1>' +
    '<p class="form-subtitle">Search a job title, then tell us how long you have done this kind of work.</p>' +
    pickerHtml() +
    '<div class="stack" style="margin-top:18px">' +
    '<label class="form-label" for="years">Years of experience</label>' +
    '<input class="form-input" id="years" inputmode="numeric" type="number" min="0" max="60" value="' + esc(state.profile.years) + '">' +
    '<p class="form-hint">Count paid work in this kind of role. Use 0 if you are just starting.</p>' +
    "</div>" +
    '<p class="form-error" id="form-error" role="alert"></p>' +
    '<div class="form-actions"><button class="btn-navy btn-block" id="continue" type="button">Continue</button>' +
    '<button class="btn-ghost btn-block" id="back" type="button">Back</button></div>' +
    "</div></div></div>"
  );
  bindPicker();
  document.getElementById("years").value = state.profile.years;
  document.getElementById("back").onclick = showIntro;
  document.getElementById("continue").onclick = () => {
    const error = document.getElementById("form-error");
    if (!captureRole()) {
      error.textContent = state.profile.other
        ? "Enter your job title to continue."
        : "Choose a job title to continue.";
      return;
    }
    const years = readYears();
    if (years == null) {
      error.textContent = "Enter years of experience from 0 to 60.";
      return;
    }
    state.profile.years = String(years);
    state.step = 0;
    showQuestion();
  };
}

function showUpload() {
  mount(
    '<div class="screen-content">' + header("Resume", 8) +
    '<div class="content-wrap"><div class="card">' +
    '<h1 class="form-title">Upload a resume</h1>' +
    '<p class="form-subtitle">PDF, DOCX, or TXT. Up to 5 MB. We read it to suggest a title and skills, then discard the file. Nothing is saved to disk.</p>' +
    '<label class="upload-zone" id="drop">' +
    "<strong>Choose a file</strong><span>or drop it here</span>" +
    '<input id="file" type="file" accept=".pdf,.docx,.txt,application/pdf,text/plain">' +
    "</label>" +
    '<p class="form-error" id="form-error" role="alert"></p>' +
    '<div class="form-actions"><button class="btn-ghost btn-block" id="back" type="button">Back</button></div>' +
    "</div></div></div>"
  );
  document.getElementById("back").onclick = showIntro;
  const input = document.getElementById("file");
  const zone = document.getElementById("drop");
  input.onchange = () => { if (input.files[0]) sendResume(input.files[0]); };
  zone.addEventListener("dragover", (event) => { event.preventDefault(); });
  zone.addEventListener("drop", (event) => {
    event.preventDefault();
    const file = event.dataTransfer.files && event.dataTransfer.files[0];
    if (file) sendResume(file);
  });
}

async function sendResume(file) {
  const error = document.getElementById("form-error");
  if (file.size > 5 * 1024 * 1024) {
    error.textContent = "Please use a file under 5 MB.";
    return;
  }
  error.textContent = "Reading your resume.";
  const body = new FormData();
  body.append("resume", file, file.name);
  try {
    const res = await fetch("/api/parse-resume", { method: "POST", body });
    const data = await res.json();
    if (!res.ok) {
      error.textContent = data.error || "We could not read that file. Try a different export, or enter your role instead.";
      return;
    }
    state.profile.source = "resume";
    state.profile.skills = data.skills || [];
    state.profile.years = data.years == null ? "" : String(data.years);
    state.notice = data.message || "";
    if (data.matched && data.titleId) {
      const job = state.jobs.find((item) => item.id === data.titleId);
      state.profile.other = false;
      state.profile.titleId = data.titleId;
      state.profile.title = data.title;
      state.profile.field = job ? job.field : data.field || "";
      state.profile.fieldKey = job ? job.fieldKey : data.fieldKey || "general";
    } else {
      state.profile.other = true;
      state.profile.titleId = "";
      state.profile.title = "";
      state.profile.fieldKey = "general";
    }
    showConfirm();
  } catch (err) {
    error.textContent = "We could not read that file. Try a different export, or enter your role instead.";
  }
}

function showConfirm() {
  mount(
    '<div class="screen-content">' + header("Confirm", 14) +
    '<div class="content-wrap"><div class="card">' +
    '<h1 class="form-title">Does this title fit?</h1>' +
    '<p class="form-subtitle">' + esc(state.notice || "Confirm the title we should use, then continue.") + "</p>" +
    pickerHtml() +
    '<div class="stack" style="margin-top:18px">' +
    '<label class="form-label" for="years">Years of experience</label>' +
    '<input class="form-input" id="years" inputmode="numeric" type="number" min="0" max="60">' +
    "</div>" +
    '<div class="stack" style="margin-top:18px"><span class="form-label">Skills we noticed</span>' +
    '<div class="chips" id="chips"></div>' +
    '<p class="form-hint">Tap a skill to remove it. These travel into your report. The resume file does not.</p></div>' +
    '<p class="form-error" id="form-error" role="alert"></p>' +
    '<div class="form-actions"><button class="btn-navy btn-block" id="continue" type="button">Continue</button>' +
    '<button class="btn-ghost btn-block" id="back" type="button">Upload a different file</button></div>' +
    "</div></div></div>"
  );
  bindPicker();
  document.getElementById("years").value = state.profile.years;
  renderChips();
  document.getElementById("back").onclick = showUpload;
  document.getElementById("continue").onclick = () => {
    const error = document.getElementById("form-error");
    if (!captureRole()) {
      error.textContent = "Choose or enter a job title to continue.";
      return;
    }
    const years = readYears();
    if (years == null) {
      error.textContent = "Enter years of experience from 0 to 60.";
      return;
    }
    state.profile.years = String(years);
    state.profile.source = "resume";
    state.step = 0;
    showQuestion();
  };
}

function renderChips() {
  const box = document.getElementById("chips");
  if (!box) return;
  if (!state.profile.skills.length) {
    box.innerHTML = '<p class="form-hint">None detected. You can still continue.</p>';
    return;
  }
  box.innerHTML = state.profile.skills.map((skill, index) =>
    '<button type="button" class="chip" data-index="' + index + '">' + esc(skill) + "</button>"
  ).join("");
  box.querySelectorAll(".chip").forEach((button) => {
    button.onclick = () => {
      state.profile.skills.splice(Number(button.dataset.index), 1);
      renderChips();
    };
  });
}

function pickerHtml() {
  const shown = state.profile.other ? "" : state.profile.title;
  const otherHidden = state.profile.other ? "" : " hidden";
  return (
    '<div class="stack combo" id="combo">' +
    '<label class="form-label" for="job-search">Current role</label>' +
    '<input class="form-input" id="job-search" type="text" autocomplete="off" placeholder="Search titles, such as nurse, teacher, or bookkeeper" value="' + esc(shown) + '" role="combobox" aria-expanded="false" aria-controls="job-panel">' +
    '<div class="combo-panel" id="job-panel" hidden></div>' +
    "</div>" +
    '<div class="stack" id="other-wrap"' + otherHidden + ' style="margin-top:14px">' +
    '<label class="form-label" for="custom-title">Your job title</label>' +
    '<input class="form-input" id="custom-title" type="text" maxlength="80" value="' + esc(state.profile.other ? state.profile.title : "") + '">' +
    "</div>"
  );
}

function bindPicker() {
  const input = document.getElementById("job-search");
  const panel = document.getElementById("job-panel");
  const otherWrap = document.getElementById("other-wrap");
  let options = [];

  function paint(query) {
    const q = query.trim().toLowerCase();
    const matches = state.jobs.filter((job) => !q || job.title.toLowerCase().includes(q) || job.field.toLowerCase().includes(q)).slice(0, 80);
    const groups = [];
    const map = new Map();
    for (const job of matches) {
      if (!map.has(job.field)) {
        const group = { field: job.field, jobs: [] };
        map.set(job.field, group);
        groups.push(group);
      }
      map.get(job.field).jobs.push(job);
    }
    let html = "";
    options = [];
    for (const group of groups) {
      html += '<div class="combo-group">' + esc(group.field) + "</div>";
      for (const job of group.jobs) {
        const index = options.length;
        options.push({ type: "job", job });
        html += '<button type="button" class="combo-option" data-index="' + index + '">' + esc(job.title) + "</button>";
      }
    }
    const otherIndex = options.length;
    options.push({ type: "other" });
    html += '<button type="button" class="combo-option" data-index="' + otherIndex + '">Other, my title is not listed</button>';
    if (!matches.length) html = '<div class="combo-empty">No listed title matches. You can use Other.</div>' + html;
    panel.innerHTML = html;
    panel.hidden = false;
    input.setAttribute("aria-expanded", "true");
  }

  function choose(item) {
    if (item.type === "other") {
      state.profile.other = true;
      state.profile.titleId = "";
      state.profile.fieldKey = "general";
      input.value = "";
      otherWrap.hidden = false;
      const custom = document.getElementById("custom-title");
      custom.focus();
    } else {
      state.profile.other = false;
      state.profile.titleId = item.job.id;
      state.profile.title = item.job.title;
      state.profile.field = item.job.field;
      state.profile.fieldKey = item.job.fieldKey;
      input.value = item.job.title;
      otherWrap.hidden = true;
    }
    panel.hidden = true;
    input.setAttribute("aria-expanded", "false");
  }

  input.addEventListener("focus", () => paint(input.value));
  input.addEventListener("input", () => {
    state.profile.titleId = "";
    state.profile.other = false;
    paint(input.value);
  });
  input.addEventListener("keydown", (event) => {
    if (event.key === "Escape") {
      panel.hidden = true;
      input.setAttribute("aria-expanded", "false");
    }
    if (event.key === "Enter" && !panel.hidden && options[0]) {
      event.preventDefault();
      choose(options[0].type === "job" ? options[0] : options[0]);
    }
  });
  panel.addEventListener("mousedown", (event) => {
    const button = event.target.closest("[data-index]");
    if (!button) return;
    event.preventDefault();
    choose(options[Number(button.dataset.index)]);
  });
  document.addEventListener("click", function onDoc(event) {
    if (!document.getElementById("combo")) {
      document.removeEventListener("click", onDoc);
      return;
    }
    if (!event.target.closest("#combo")) {
      panel.hidden = true;
      input.setAttribute("aria-expanded", "false");
    }
  });
}

function captureRole() {
  const custom = document.getElementById("custom-title");
  if (state.profile.other || (custom && !custom.hidden && custom.offsetParent !== null && custom.value.trim() && !state.profile.titleId)) {
    const typed = (custom && custom.value || "").trim();
    if (!typed) return false;
    const exact = state.jobs.find((job) => job.title.toLowerCase() === typed.toLowerCase());
    if (exact) {
      state.profile.other = false;
      state.profile.titleId = exact.id;
      state.profile.title = exact.title;
      state.profile.field = exact.field;
      state.profile.fieldKey = exact.fieldKey;
      return true;
    }
    state.profile.other = true;
    state.profile.titleId = "";
    state.profile.title = typed;
    state.profile.field = "";
    state.profile.fieldKey = "general";
    return true;
  }
  if (state.profile.titleId) return true;
  const typed = document.getElementById("job-search").value.trim();
  const exact = state.jobs.find((job) => job.title.toLowerCase() === typed.toLowerCase());
  if (!exact) return false;
  state.profile.other = false;
  state.profile.titleId = exact.id;
  state.profile.title = exact.title;
  state.profile.field = exact.field;
  state.profile.fieldKey = exact.fieldKey;
  return true;
}

function readYears() {
  const raw = document.getElementById("years").value.trim();
  if (raw === "") return null;
  const number = Number(raw);
  if (!Number.isInteger(number) || number < 0 || number > 60) return null;
  return number;
}

function showQuestion() {
  const index = state.step;
  const question = state.questions[index];
  const prompt = (question.prompt && (question.prompt[state.profile.fieldKey] || question.prompt.default)) || "";
  const selected = state.answers[question.id];
  const buttons = state.scale.map((label, i) => {
    const value = i + 1;
    const on = selected === value ? " selected" : "";
    return '<div class="scale-item"><button type="button" class="scale-btn' + on + '" data-value="' + value + '" aria-label="' + esc(label) + '"><span class="scale-num">' + value + "</span></button></div>";
  }).join("");
  mount(
    '<div class="screen-content">' + header("Question " + (index + 1) + " of 10", Math.round(((index + 1) / 10) * 100)) +
    '<div class="content-wrap"><div class="card">' +
    '<div class="question-kicker">Human strengths</div>' +
    '<h1 class="question-text">' + esc(prompt) + "</h1>" +
    '<div class="scale-ends"><span>' + esc(state.scale[0]) + "</span><span>" + esc(state.scale[4]) + "</span></div>" +
    '<div class="scale-row" role="radiogroup" aria-label="Rating">' + buttons + "</div>" +
    '<p class="form-error" id="form-error" role="alert"></p>' +
    '<div class="row-actions"><button class="btn-ghost" id="back" type="button">Back</button>' +
    '<button class="btn-navy" id="continue" type="button">Continue</button></div>' +
    "</div></div></div>"
  );
  document.querySelectorAll(".scale-btn").forEach((button) => {
    button.onclick = () => {
      state.answers[question.id] = Number(button.dataset.value);
      document.querySelectorAll(".scale-btn").forEach((item) => item.classList.remove("selected"));
      button.classList.add("selected");
    };
  });
  document.getElementById("back").onclick = () => {
    if (index === 0) {
      if (state.profile.source === "resume") showConfirm();
      else showRole();
      return;
    }
    state.step -= 1;
    showQuestion();
  };
  document.getElementById("continue").onclick = () => {
    if (!state.answers[question.id]) {
      document.getElementById("form-error").textContent = "Choose a rating to continue.";
      return;
    }
    if (index === 9) showEmail();
    else {
      state.step += 1;
      showQuestion();
    }
  };
}

function showEmail() {
  mount(
    '<div class="screen-content">' + header("Your report", 100) +
    '<div class="content-wrap"><div class="card">' +
    '<h1 class="form-title">Keep a record?</h1>' +
    '<p class="form-subtitle">Leave your name and email if you want this snapshot kept, or skip and view your report now. We do not email the report from this page.</p>' +
    '<div class="stack"><label class="form-label" for="person-name">Name</label>' +
    '<input class="form-input" id="person-name" autocomplete="name"></div>' +
    '<div class="stack" style="margin-top:14px"><label class="form-label" for="person-email">Email</label>' +
    '<input class="form-input" id="person-email" autocomplete="email" inputmode="email"></div>' +
    '<p class="form-error" id="form-error" role="alert"></p>' +
    '<div class="form-actions"><button class="btn-navy btn-block" id="see" type="button">See my report</button>' +
    '<button class="btn-ghost btn-block" id="skip" type="button">Skip for now</button></div>' +
    "</div></div></div>"
  );
  document.getElementById("skip").onclick = () => submitReport("", "");
  document.getElementById("see").onclick = () => {
    const name = document.getElementById("person-name").value.trim();
    const email = document.getElementById("person-email").value.trim();
    if (!name && !email) {
      submitReport("", "");
      return;
    }
    if (!name || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
      document.getElementById("form-error").textContent = "Enter your name and a valid email, or skip.";
      return;
    }
    submitReport(name, email);
  };
}

function showProcessing() {
  mount(
    '<div class="screen-full"><div class="inner">' +
    '<div class="spinner-ring"></div>' +
    '<h1 class="processing-headline">Reading your strengths</h1>' +
    '<p class="processing-msg" id="processing-msg">Matching human centered careers</p>' +
    "</div></div>"
  );
  const lines = ["Matching human centered careers", "Reading automation exposure", "Shaping your transition plan"];
  let i = 0;
  const node = document.getElementById("processing-msg");
  state.timer = setInterval(() => {
    i = (i + 1) % lines.length;
    if (node) node.textContent = lines[i];
  }, 700);
}

async function submitReport(name, email) {
  showProcessing();
  const started = Date.now();
  try {
    const res = await fetch("/api/report", {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({
        title: state.profile.title,
        titleId: state.profile.titleId,
        years: Number(state.profile.years),
        source: state.profile.source,
        skills: state.profile.skills,
        answers: state.answers,
        name,
        email,
      }),
    });
    const data = await res.json();
    const wait = Math.max(0, 700 - (Date.now() - started));
    await new Promise((resolve) => setTimeout(resolve, wait));
    clearInterval(state.timer);
    if (!res.ok) {
      showEmail();
      const error = document.getElementById("form-error");
      if (error) error.textContent = data.error || "Something went wrong building your report. Please try again.";
      return;
    }
    showResults(data.report, { saved: data.saved, gaveContact: Boolean(name && email) });
  } catch (err) {
    clearInterval(state.timer);
    showEmail();
    const error = document.getElementById("form-error");
    if (error) error.textContent = "Something went wrong building your report. Please try again.";
  }
}

function showResults(report, meta) {
  const scores = report.scores.map((row) =>
    '<div class="score-row"><div class="score-label">' + esc(row.label) + "</div>" +
    '<div class="score-track" aria-hidden="true"><div class="score-fill" style="width:' + row.score + '%"></div></div>' +
    '<div class="score-num">' + row.score + "</div></div>"
  ).join("");
  const skills = report.transferable.map((skill) => '<span class="skill-pill">' + esc(skill) + "</span>").join("");
  const careers = (list) => list.map((item, index) =>
    '<article class="career-card"><div class="career-rank">' + String(index + 1).padStart(2, "0") + "</div><div>" +
    '<h3 class="career-name">' + esc(item.name) + "</h3>" +
    '<p class="career-cat">' + esc(item.category) + "</p>" +
    '<p class="career-why">' + esc(item.why) + "</p></div></article>"
  ).join("");
  const bullets = (items) => "<ul>" + items.map((item) => "<li>" + esc(item) + "</li>").join("") + "</ul>";
  let saved = "";
  if (meta.gaveContact && meta.saved) {
    saved = '<p class="saved-note">A record of this snapshot has been kept.</p>';
  } else if (meta.gaveContact) {
    saved = '<p class="saved-note">This copy stays on your screen. A stored record was not created.</p>';
  }
  const roleLine = report.title + " · " + report.field + " · " + yearsLabel(report.years);
  mount(
    '<div id="results">' +
    '<header class="results-header"><div class="results-header-inner">' +
    '<div class="results-label">Future Human Index</div>' +
    '<h1 class="results-name">' + esc(report.archetype) + "</h1>" +
    '<p class="results-role">' + esc(roleLine) + "</p>" +
    '<p class="results-disclaimer">' + esc(report.disclaimer) + "</p>" +
    '<div class="results-actions"><button class="btn-gold" id="print" type="button">Print this report</button>' +
    '<button class="btn-ghost-light" id="restart" type="button">Start over</button></div>' +
    saved +
    "</div></header>" +
    '<section class="results-section"><h2 class="section-title">Trait scores</h2>' +
    '<p class="section-lead">Each score is out of 100. Higher means this strength showed up more clearly in your answers.</p>' +
    '<div class="score-list">' + scores + "</div></section>" +
    '<section class="results-section section-band"><h2 class="section-title">Automation exposure</h2>' +
    '<p class="section-lead">For your current occupation, ' + esc(report.title) + ".</p>" +
    '<div class="exposure-card"><span class="pill pill-' + esc(report.exposure.level) + '">' + esc(report.exposure.label) + "</span>" +
    "<p>" + esc(report.exposure.explanation) + "</p>" +
    '<p class="exposure-note">' + esc(report.exposure.note) + "</p></div></section>" +
    '<section class="results-section"><h2 class="section-title">Transferable human skills</h2>' +
    '<div class="skill-cloud">' + (skills || '<p class="section-lead">Your answers still point to the careers below.</p>') + "</div></section>" +
    '<section class="results-section section-band"><h2 class="section-title">Ten careers that fit</h2>' +
    '<p class="section-lead">Existing human centered work, ranked from your strengths.</p>' +
    '<div class="career-list">' + careers(report.existing) + "</div></section>" +
    '<section class="results-section"><h2 class="section-title">Five emerging careers</h2>' +
    '<p class="section-lead">Newer roles taking shape in the AI economy.</p>' +
    '<div class="career-list">' + careers(report.emerging) + "</div></section>" +
    '<section class="results-section section-band"><h2 class="section-title">Skills to develop before 2030</h2>' +
    bullets(report.develop) + "</section>" +
    '<section class="results-section"><h2 class="section-title">Retraining</h2>' +
    '<article class="prose-card"><div class="idea-label">' + esc(report.retraining.level) + "</div>" +
    "<p>" + esc(report.retraining.detail) + "</p></article></section>" +
    '<section class="results-section section-band"><h2 class="section-title">Your 30, 90 and 180 day plan</h2>' +
    '<div class="plan-grid">' +
    '<article class="plan-card"><div class="plan-kicker">30</div><div class="plan-label">Days</div>' + bullets(report.plan.d30) + "</article>" +
    '<article class="plan-card"><div class="plan-kicker">90</div><div class="plan-label">Days</div>' + bullets(report.plan.d90) + "</article>" +
    '<article class="plan-card"><div class="plan-kicker">180</div><div class="plan-label">Days</div>' + bullets(report.plan.d180) + "</article>" +
    "</div></section>" +
    '<section class="results-section"><h2 class="section-title">Entrepreneurial paths</h2>' +
    report.entrepreneurial.map((idea) => '<article class="idea-card">' + esc(idea) + "</article>").join("") +
    "</section>" +
    '<section class="results-section section-band"><h2 class="section-title">Five year and ten year outlook</h2>' +
    '<article class="prose-card"><div class="idea-label">Five years</div><p>' + esc(report.outlook.five) + "</p></article>" +
    '<article class="prose-card"><div class="idea-label">Ten years</div><p>' + esc(report.outlook.ten) + "</p></article></section>" +
    '<section class="cta-band"><div class="intro-brand">Mabonx</div>' +
    "<h2>Want a full personalized report?</h2>" +
    "<p>This snapshot is a starting point. Mabonx can sit with your real story and turn it into a personal plan.</p>" +
    '<a class="btn-gold" href="https://mabonx.com" target="_blank" rel="noopener noreferrer">Visit Mabonx</a></section>' +
    '<p class="foot-disclaimer">' + esc(report.disclaimer) + "</p></div>"
  );
  document.getElementById("print").onclick = () => window.print();
  document.getElementById("restart").onclick = () => {
    state.profile = blankProfile();
    state.answers = {};
    state.step = 0;
    showIntro();
  };
}

boot();
