"""Private admin pages for saved submissions. Disabled (404) unless ADMIN_PASSWORD is set."""

from __future__ import annotations

import csv
import hmac
import io
import logging
import os
import secrets
import threading
import time

from flask import Blueprint, Response, abort, redirect, render_template, request, send_file, session, url_for

from mabonx import store

log = logging.getLogger("mabonx")
bp = Blueprint("admin", __name__, url_prefix="/admin")

SESSION_SECONDS = 8 * 3600
PAGE_SIZE = 50
FAIL_DELAY = 1.0           # seconds of delay after a wrong password
IP_FAIL_LIMIT = 5          # wrong passwords per IP per window
GLOBAL_FAIL_LIMIT = 30     # wrong passwords from anyone per window
FAIL_WINDOW = 15 * 60

_fails: dict[str, list[float]] = {}
_lock = threading.Lock()


def reset_limits():
    with _lock:
        _fails.clear()


def _password() -> str:
    return os.environ.get("ADMIN_PASSWORD") or ""


def _ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()[:64] or "unknown"
    return (request.remote_addr or "unknown")[:64]


def _recent(key: str, now: float) -> list[float]:
    stamps = [s for s in _fails.get(key, []) if now - s < FAIL_WINDOW]
    _fails[key] = stamps
    return stamps


def _locked(ip: str) -> bool:
    now = time.time()
    with _lock:
        return len(_recent(ip, now)) >= IP_FAIL_LIMIT or len(_recent("*", now)) >= GLOBAL_FAIL_LIMIT


def _record_fail(ip: str):
    now = time.time()
    with _lock:
        _recent(ip, now).append(now)
        _recent("*", now).append(now)


def _csrf() -> str:
    token = session.get("admin_csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["admin_csrf"] = token
    return token


def _csrf_ok() -> bool:
    sent = request.form.get("csrf") or ""
    want = session.get("admin_csrf") or ""
    return bool(want) and hmac.compare_digest(sent.encode(), want.encode())


def _logged_in() -> bool:
    started = session.get("admin_at")
    return isinstance(started, (int, float)) and time.time() - started < SESSION_SECONDS


@bp.before_request
def _gate():
    if not _password():
        abort(404)
    if request.endpoint in {"admin.login"}:
        return None
    if not _logged_in():
        return redirect(url_for("admin.login"))
    return None


@bp.after_request
def _headers(resp):
    resp.headers["X-Robots-Tag"] = "noindex, nofollow, noarchive"
    resp.headers["Cache-Control"] = "no-store"
    return resp


@bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        if _logged_in():
            return redirect(url_for("admin.index"))
        return render_template("admin_login.html", csrf=_csrf(), error=None)
    if not _csrf_ok():
        return render_template("admin_login.html", csrf=_csrf(), error="That form expired. Please try again."), 400
    ip = _ip()
    if _locked(ip):
        return render_template("admin_login.html", csrf=_csrf(), error="Too many tries. Please wait a few minutes."), 429
    given = (request.form.get("password") or "").encode()
    if hmac.compare_digest(given, _password().encode()):
        csrf_keep = session.get("admin_csrf")
        session.clear()
        session["admin_csrf"] = csrf_keep or secrets.token_urlsafe(32)
        session["admin_at"] = time.time()
        return redirect(url_for("admin.index"), code=303)
    _record_fail(ip)
    time.sleep(FAIL_DELAY)
    log.warning("admin login failed")
    return render_template("admin_login.html", csrf=_csrf(), error="That password isn’t right."), 401


@bp.post("/logout")
def logout():
    if not _csrf_ok():
        abort(400)
    session.pop("admin_at", None)
    return redirect(url_for("admin.login"), code=303)


@bp.get("/")
def index():
    query = (request.args.get("q") or "").strip()[:80]
    try:
        page = max(1, int(request.args.get("page", "1")))
    except ValueError:
        page = 1
    total = store.count(query)
    rows = store.search(query, PAGE_SIZE, (page - 1) * PAGE_SIZE)
    pages = max(1, -(-total // PAGE_SIZE))
    return render_template("admin_list.html", rows=rows, q=query, page=page, pages=pages, total=total, csrf=_csrf())


@bp.get("/<int:row_id>")
def detail(row_id: int):
    item = store.get(row_id)
    if not item:
        abort(404)
    return render_template("admin_detail.html", item=item, has_pdf=store.pdf_path(row_id) is not None, csrf=_csrf())


@bp.get("/<int:row_id>/pdf")
def pdf(row_id: int):
    item = store.get(row_id)
    path = store.pdf_path(row_id) if item else None
    if not item or not path:
        abort(404)
    safe = "".join(ch for ch in item["preferred"] if ch.isalnum())[:40] or "Report"
    return send_file(path, mimetype="application/pdf", as_attachment=True,
                     download_name=f"Mabonx-Cosmic-Architecture-{safe}-{row_id}.pdf")


def _cell(value) -> str:
    text = "" if value is None else str(value)
    # Stop spreadsheet apps from running a cell that starts like a formula.
    if text and text[0] in "=+-@\t\r":
        return "'" + text
    return text


@bp.get("/export.csv")
def export_csv():
    query = (request.args.get("q") or "").strip()[:80]
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(store.COLUMNS)
    offset = 0
    while True:
        rows = store.search(query, 500, offset)
        if not rows:
            break
        for row in rows:
            writer.writerow([_cell(row[col]) for col in store.COLUMNS])
        offset += 500
    return Response(out.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": 'attachment; filename="mabonx-submissions.csv"'})
