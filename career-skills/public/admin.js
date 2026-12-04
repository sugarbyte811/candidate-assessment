"use strict";

const TOKEN_KEY = "fhi_admin_token";

function esc(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;",
  }[ch]));
}

async function load(token) {
  const error = document.getElementById("admin-error");
  error.textContent = "";
  const res = await fetch("/api/admin/submissions", { headers: { "x-admin-token": token } });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    error.textContent = data.error || "That token was not accepted.";
    sessionStorage.removeItem(TOKEN_KEY);
    return;
  }
  sessionStorage.setItem(TOKEN_KEY, token);
  const list = document.getElementById("admin-list");
  const form = document.getElementById("admin-form");
  form.hidden = true;
  list.hidden = false;
  const note = data.storage === "off"
    ? '<p class="storage-note">Saving is off because DATABASE_URL is not set. The assessment still runs. New submissions are not stored.</p>'
    : "";
  const cards = (data.submissions || []).map((row) =>
    '<article class="admin-card"><strong>' + esc(row.title || "Untitled") + "</strong>" +
    '<div class="admin-meta">' + esc(row.createdAt || "") + " · " + esc(row.source || "") +
    (row.years == null ? "" : " · " + esc(row.years) + " years") + "</div>" +
    '<div class="admin-meta">' + esc(row.name || "No name") + (row.email ? " · " + esc(row.email) : "") + "</div>" +
    '<div class="admin-meta">' + esc(row.field || "") + "</div></article>"
  ).join("");
  list.innerHTML =
    '<div class="admin-toolbar"><p class="form-hint">' + (data.submissions || []).length + ' shown</p>' +
    '<button class="btn-navy" id="export" type="button">Export CSV</button></div>' +
    note +
    '<div class="admin-cards">' + (cards || '<p class="form-hint">No submissions yet.</p>') + "</div>";
  document.getElementById("export").onclick = () => exportCsv(token);
}

async function exportCsv(token) {
  const res = await fetch("/api/admin/export", { headers: { "x-admin-token": token } });
  if (!res.ok) {
    const data = await res.json().catch(() => ({}));
    document.getElementById("admin-error").textContent = data.error || "Export failed.";
    return;
  }
  const blob = await res.blob();
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "future_human_index_submissions.csv";
  link.click();
  URL.revokeObjectURL(link.href);
}

document.getElementById("admin-form").addEventListener("submit", (event) => {
  event.preventDefault();
  load(document.getElementById("admin-token").value);
});

const existing = sessionStorage.getItem(TOKEN_KEY);
if (existing) load(existing);
