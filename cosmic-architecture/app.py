"""Mabonx Cosmic Architecture web app. Submissions are saved under DATA_DIR for the private admin pages."""

from __future__ import annotations

import logging
import os
import secrets
import threading
import time
from datetime import date
from pathlib import Path

from flask import Flask, redirect, render_template, request, send_file, session, url_for
from io import BytesIO

from mabonx import store
from mabonx.admin import bp as admin_bp
from mabonx.geocode import PlaceLookupError, PlaceNotFound, lookup, place_from_selection
from mabonx.hd import EngineError
from mabonx.mailer import send_report
from mabonx.reading import build_pdf, build_reading
from mabonx.validate import FormError, parse_form

ROOT = Path(__file__).resolve().parent
log = logging.getLogger("mabonx")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

app = Flask(__name__, template_folder=str(ROOT / "templates"), static_folder=str(ROOT / "static"))
app.config["MAX_CONTENT_LENGTH"] = 32 * 1024
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.register_blueprint(admin_bp)

_reports: dict[str, dict] = {}
_hits: dict[str, list[float]] = {}
_lock = threading.Lock()
TTL = 30 * 60
MAX_REPORTS = 30
FONTS = {
    "PlayfairDisplay-Regular.ttf", "PlayfairDisplay-SemiBold.ttf", "PlayfairDisplay-Italic.ttf",
    "Jost-Regular.ttf", "Jost-Medium.ttf", "Jost-SemiBold.ttf", "DejaVuSans.ttf",
}


def reset_rate_limits():
    with _lock:
        _hits.clear()


def _limit() -> int:
    try:
        return max(1, int(os.environ.get("RATE_LIMIT_PER_HOUR", "8")))
    except ValueError:
        return 8


def _client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()[:64] or "unknown"
    return (request.remote_addr or "unknown")[:64]


def _allow(ip: str) -> bool:
    now = time.time()
    with _lock:
        recent = [stamp for stamp in _hits.get(ip, []) if now - stamp < 3600]
        if len(recent) >= _limit():
            _hits[ip] = recent
            return False
        recent.append(now)
        _hits[ip] = recent
        return True


def _prune(now: float | None = None):
    now = now or time.time()
    expired = [token for token, item in _reports.items() if item["expires"] < now]
    for token in expired:
        _reports.pop(token, None)
    while len(_reports) > MAX_REPORTS:
        oldest = min(_reports, key=lambda token: _reports[token]["expires"])
        _reports.pop(oldest, None)


def _csrf() -> str:
    token = session.get("csrf")
    if not token:
        token = secrets.token_urlsafe(32)
        session["csrf"] = token
    return token


def _form_values():
    keys = (
        "full_name", "preferred", "birth_date", "birth_time", "city", "state", "country",
        "email", "latitude", "longitude", "timezone",
    )
    return {key: request.form.get(key, "") for key in keys}


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/fonts/<name>")
def font_file(name: str):
    if name not in FONTS:
        return {"ok": False}, 404
    return send_file(ROOT / "fonts" / name)


@app.get("/")
def index():
    return render_template("form.html", csrf=_csrf(), values={}, error=None, unknown=False, consent=False)


@app.post("/reading")
def create_reading():
    if request.form.get("csrf") != session.get("csrf"):
        return render_template(
            "message.html",
            title="Please start again",
            body="That form expired. Refresh the page and send it once more.",
        ), 400
    if not _allow(_client_ip()):
        return render_template(
            "message.html",
            title="A short pause",
            body="Too many readings were requested from this connection in the last hour. Please wait a little while and try again.",
        ), 429
    values = _form_values()
    unknown = request.form.get("unknown_time") in {"on", "1", "true", "yes"}
    consent = request.form.get("consent") in {"on", "1", "true", "yes"}
    try:
        fields = parse_form(request.form, today=date.today())
        place = place_from_selection(
            fields["city"], fields["state"], fields["country"],
            request.form.get("latitude"), request.form.get("longitude"), request.form.get("timezone"),
        )
        if place is None:
            place = lookup(fields["city"], fields["state"], fields["country"])
        reading = build_reading(
            full_name=fields["full_name"],
            preferred=fields["preferred"],
            year=fields["year"],
            month=fields["month"],
            day=fields["day"],
            hour=fields["hour"],
            minute=fields["minute"],
            time_known=fields["time_known"],
            place_label=place["label"],
            lat=place["lat"],
            lon=place["lon"],
            tz_name=place["tz"],
        )
        pdf = build_pdf(reading)
        status = send_report(fields["email"], fields["preferred"], pdf)
    except FormError as exc:
        return render_template("form.html", csrf=_csrf(), values=values, error=exc.message, unknown=unknown, consent=consent), 400
    except PlaceNotFound:
        return render_template(
            "form.html", csrf=_csrf(), values=values, unknown=unknown, consent=consent,
            error="We couldn’t find that birth place. Try the city and country, for example Austin, Texas, United States.",
        ), 400
    except (PlaceLookupError, EngineError) as exc:
        log.error("reading failed: %s", type(exc).__name__)
        return render_template(
            "message.html",
            title="We couldn’t finish that",
            body="The place lookup or the chart engine didn’t answer just now. Nothing was saved. Please try again in a moment.",
        ), 503
    except Exception as exc:
        log.error("reading failed: %s", type(exc).__name__)
        return render_template(
            "message.html",
            title="We couldn’t finish that",
            body="Something went wrong while making the report. Nothing was saved. Please try again in a moment.",
        ), 500

    token = secrets.token_urlsafe(32)
    # Saving is best effort: store.save_submission never raises, so the taker always gets the report.
    store.save_submission(
        token=token,
        full_name=fields["full_name"],
        preferred=fields["preferred"],
        email=fields["email"],
        birth_date=f"{fields['year']:04d}-{fields['month']:02d}-{fields['day']:02d}",
        birth_time=f"{fields['hour']:02d}:{fields['minute']:02d}" if fields["time_known"] else "unknown",
        city=fields["city"],
        state=fields["state"],
        country=fields["country"],
        consent=consent,
        email_status=status,
        pdf=pdf,
    )
    with _lock:
        _prune()
        _reports[token] = {
            "pdf": pdf,
            "expires": time.time() + TTL,
            "summary": {
                "preferred": reading["preferred"],
                "sun_sign": reading["sun_sign"],
                "type": reading["hd"].get("type"),
                "life_path": reading["num"]["lifepath"],
                "time_known": reading["time_known"],
                "email_status": status,
            },
        }
    log.info("report ready")
    return redirect(url_for("show_reading", token=token), code=303)


def _load(token: str):
    with _lock:
        _prune()
        item = _reports.get(token)
        if not item or item["expires"] < time.time():
            _reports.pop(token, None)
            return None
        return item


@app.get("/reading/<token>")
def show_reading(token: str):
    item = _load(token)
    if not item:
        return render_template(
            "message.html",
            title="This link has expired",
            body="The report isn’t stored. You can create it again, and it will only live long enough for you to download it.",
        ), 404
    return render_template("result.html", summary=item["summary"], token=token)


@app.get("/reading/<token>/download")
def download(token: str):
    item = _load(token)
    if not item:
        return render_template(
            "message.html",
            title="This link has expired",
            body="The report isn’t stored. You can create it again from the beginning.",
        ), 404
    preferred = item["summary"]["preferred"]
    safe = "".join(ch for ch in preferred if ch.isalnum())[:40] or "Report"
    return send_file(
        BytesIO(item["pdf"]),
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"Mabonx-Cosmic-Architecture-{safe}.pdf",
    )


@app.errorhandler(404)
def missing(_exc):
    return render_template("message.html", title="That page isn’t here", body="Head back to the form and we’ll start fresh."), 404


@app.errorhandler(500)
def crashed(_exc):
    return render_template("message.html", title="Something went wrong", body="Please try again in a moment. Nothing was saved."), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
