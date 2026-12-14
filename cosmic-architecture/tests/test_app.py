"""Form, privacy, rate limit, and download behavior."""

import re
import smtplib

import pytest

import app as web
from mabonx.mailer import send_report


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("DATA_DIR", str(tmp_path / "data"))
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)
    monkeypatch.setenv("RATE_LIMIT_PER_HOUR", "8")
    for key in ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASS", "MAIL_FROM"):
        monkeypatch.delenv(key, raising=False)
    web.reset_rate_limits()

    def fake_lookup(city, state, country):
        return {
            "lat": 26.7153,
            "lon": -80.0534,
            "label": "West Palm Beach, Palm Beach County, Florida, United States",
            "tz": "America/New_York",
        }

    monkeypatch.setattr(web, "lookup", fake_lookup)
    web.app.config["TESTING"] = True
    return web.app.test_client()


def _csrf(client):
    page = client.get("/")
    assert page.status_code == 200
    match = re.search(r'name="csrf" value="([^"]+)"', page.get_data(as_text=True))
    assert match
    return match.group(1)


def _jane(token, **extra):
    data = {
        "csrf": token,
        "full_name": "Jane Marie Example",
        "preferred": "Jane",
        "birth_date": "1990-06-15",
        "birth_time": "16:30",
        "city": "West Palm Beach",
        "state": "Florida",
        "country": "United States",
        "email": "jane@example.com",
        "consent": "on",
        "website": "",
    }
    data.update(extra)
    return data


def test_healthz():
    assert web.app.test_client().get("/healthz").get_json() == {"ok": True}


def test_reading_download_and_no_birth_data_in_logs(client, caplog):
    token = _csrf(client)
    with caplog.at_level("INFO"):
        response = client.post("/reading", data=_jane(token), follow_redirects=False)
    assert response.status_code == 303
    page = client.get(response.headers["Location"])
    text = page.get_data(as_text=True)
    assert "Download PDF" in text
    assert "Jane" in text
    assert "Manifestor" in text
    download = client.get(response.headers["Location"].rstrip("/") + "/download")
    assert download.status_code == 200
    assert download.mimetype == "application/pdf"
    assert download.data[:5] == b"%PDF-"
    logged = caplog.text
    assert "Jane Marie Example" not in logged
    assert "1990-06-15" not in logged
    assert "jane@example.com" not in logged
    assert "16:30" not in logged


def test_posted_coordinates_skip_geocoding(client, monkeypatch):
    def boom(city, state, country):
        raise AssertionError("lookup should not run")

    monkeypatch.setattr(web, "lookup", boom)
    token = _csrf(client)
    response = client.post("/reading", data=_jane(
        token, latitude="26.7153", longitude="-80.0534", timezone="America/New_York",
    ))
    assert response.status_code == 303


def test_invalid_coordinates_still_use_lookup(client, monkeypatch):
    called = {}

    def fake_lookup(city, state, country):
        called["yes"] = True
        return {
            "lat": 26.7153, "lon": -80.0534,
            "label": "West Palm Beach, Florida, United States", "tz": "America/New_York",
        }

    monkeypatch.setattr(web, "lookup", fake_lookup)
    token = _csrf(client)
    response = client.post("/reading", data=_jane(token, latitude="99", longitude="0", timezone="America/New_York"))
    assert response.status_code == 303
    assert called.get("yes") is True


def test_missing_consent_is_friendly(client):
    token = _csrf(client)
    response = client.post("/reading", data=_jane(token, consent=""))
    assert response.status_code == 400
    assert "entertainment" in response.get_data(as_text=True)


def test_unknown_place_is_friendly(client, monkeypatch):
    from mabonx.geocode import PlaceNotFound

    def missing(city, state, country):
        raise PlaceNotFound("nope")

    monkeypatch.setattr(web, "lookup", missing)
    token = _csrf(client)
    response = client.post("/reading", data=_jane(token, city="NotARealPlacezz"))
    assert response.status_code == 400
    assert "couldn’t find" in response.get_data(as_text=True).lower() or "couldn't find" in response.get_data(as_text=True).lower()


def test_rate_limit(client, monkeypatch):
    monkeypatch.setenv("RATE_LIMIT_PER_HOUR", "2")
    web.reset_rate_limits()
    token = _csrf(client)
    assert client.post("/reading", data=_jane(token)).status_code == 303
    token = _csrf(client)
    assert client.post("/reading", data=_jane(token)).status_code == 303
    token = _csrf(client)
    blocked = client.post("/reading", data=_jane(token))
    assert blocked.status_code == 429
    assert "wait" in blocked.get_data(as_text=True).lower()


def test_mailer_skips_without_smtp(monkeypatch):
    for key in ("SMTP_HOST", "SMTP_PORT", "SMTP_USER", "SMTP_PASS", "MAIL_FROM", "MAIL_BCC"):
        monkeypatch.delenv(key, raising=False)
    assert send_report("person@example.com", "Mara", b"%PDF-1.7") == "skipped"


def _smtp_env(monkeypatch, bcc=None):
    monkeypatch.setenv("SMTP_HOST", "smtp.example.com")
    monkeypatch.setenv("SMTP_PORT", "587")
    monkeypatch.setenv("SMTP_USER", "user")
    monkeypatch.setenv("SMTP_PASS", "secret")
    monkeypatch.setenv("MAIL_FROM", "reports@mabonx.com")
    if bcc is None:
        monkeypatch.delenv("MAIL_BCC", raising=False)
    else:
        monkeypatch.setenv("MAIL_BCC", bcc)


_REAL_SEND_MESSAGE = smtplib.SMTP.send_message


class _FakeSMTP:
    """Stand in for smtplib.SMTP that still uses the real BCC stripping in send_message."""

    captured = None

    def __init__(self, host, port, timeout=None, context=None):
        self.host = host
        self.port = port

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def starttls(self, context=None):
        return None

    def ehlo(self):
        return None

    def login(self, user, password):
        return None

    def ehlo_or_helo_if_needed(self):
        return None

    def sendmail(self, from_addr, to_addrs, msg, mail_options=(), rcpt_options=()):
        _FakeSMTP.captured = {"from": from_addr, "to": list(to_addrs), "msg": msg}
        return {}

    def send_message(self, message, from_addr=None, to_addrs=None, mail_options=(), rcpt_options=()):
        return _REAL_SEND_MESSAGE(self, message, from_addr, to_addrs, mail_options, rcpt_options)


def test_mail_bcc_is_delivered_but_hidden_from_the_customer(monkeypatch):
    _smtp_env(monkeypatch, "madi@mabonx.com, archive@mabonx.com")
    _FakeSMTP.captured = None
    monkeypatch.setattr("mabonx.mailer.smtplib.SMTP", _FakeSMTP)
    assert send_report("person@example.com", "Mara", b"%PDF-1.7") == "sent"
    sent = _FakeSMTP.captured
    assert sent["from"] == "reports@mabonx.com"
    assert sent["to"] == ["person@example.com", "madi@mabonx.com", "archive@mabonx.com"]
    payload = sent["msg"].decode()
    assert "To: person@example.com" in payload
    assert "madi@mabonx.com" not in payload
    assert "archive@mabonx.com" not in payload
    assert "Bcc:" not in payload


def test_mail_without_bcc_goes_only_to_the_customer(monkeypatch):
    _smtp_env(monkeypatch, None)
    _FakeSMTP.captured = None
    monkeypatch.setattr("mabonx.mailer.smtplib.SMTP", _FakeSMTP)
    assert send_report("person@example.com", "Mara", b"%PDF-1.7") == "sent"
    sent = _FakeSMTP.captured
    assert sent["to"] == ["person@example.com"]
    assert "Bcc:" not in sent["msg"].decode()


def test_consent_says_a_copy_goes_to_mabonx(client):
    page = client.get("/").get_data(as_text=True)
    start = page.index("I understand this reading")
    sentence = page[start:page.index("</span>", start)]
    assert "a copy is sent to Mabonx" in sentence
    assert "-" not in sentence
    assert "—" not in sentence
    assert "–" not in sentence


def test_engine_does_not_use_swisseph():
    import json
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    assert not (root / "node_modules" / "swisseph").exists()
    lock = json.loads((root / "package-lock.json").read_text())
    packages = lock.get("packages", {})
    assert "node_modules/swisseph" not in packages
    script = "const {getBackend}=require('free-human-design'); if(getBackend().name!=='astronomia') process.exit(1);"
    env = {k: v for k, v in __import__("os").environ.items() if k not in {"EPHE_BACKEND", "EPHE_PATH"}}
    proc = subprocess.run(["node", "-e", script], cwd=root, env=env, check=False)
    assert proc.returncode == 0
