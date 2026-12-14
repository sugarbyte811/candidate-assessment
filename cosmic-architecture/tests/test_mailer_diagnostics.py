"""Mail delivery diagnostics: password cleanup and safe failure logs."""

from mabonx import mailer


def _capture_smtp(monkeypatch):
    seen = {}

    class FakeSMTP:
        def __init__(self, host, port, timeout=None, context=None):
            seen["port"] = port

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def ehlo(self):
            pass

        def starttls(self, context=None):
            pass

        def login(self, user, password):
            seen["password"] = password

        def send_message(self, message):
            seen["sent"] = True

    monkeypatch.setattr(mailer.smtplib, "SMTP", FakeSMTP)
    monkeypatch.setattr(mailer.smtplib, "SMTP_SSL", FakeSMTP)
    return seen


def _smtp_env(monkeypatch, password):
    for key, value in {
        "SMTP_HOST": "smtp.example.com", "SMTP_PORT": "587", "SMTP_USER": "u@example.com",
        "SMTP_PASS": password, "MAIL_FROM": "Mabonx <u@example.com>",
    }.items():
        monkeypatch.setenv(key, value)


def test_spaces_in_app_password_are_removed_before_login(monkeypatch):
    _smtp_env(monkeypatch, "abcd efgh ijkl mnop")
    seen = _capture_smtp(monkeypatch)
    assert mailer.send_report("a@example.com", "Ana", b"%PDF") == "sent"
    assert seen["password"] == "abcdefghijklmnop"


def test_failure_log_names_the_stage_and_hides_the_password(monkeypatch, caplog):
    _smtp_env(monkeypatch, "abcdefghijklmnop")

    class Boom:
        def __init__(self, *a, **k):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *exc):
            return False

        def ehlo(self):
            pass

        def starttls(self, context=None):
            pass

        def login(self, user, password):
            raise mailer.smtplib.SMTPAuthenticationError(535, ("bad abcdefghijklmnop").encode())

    monkeypatch.setattr(mailer.smtplib, "SMTP", Boom)
    with caplog.at_level("ERROR", logger="mabonx"):
        assert mailer.send_report("a@example.com", "Ana", b"%PDF") == "failed"
    text = caplog.text
    assert "at login" in text and "SMTPAuthenticationError" in text
    assert "abcdefghijklmnop" not in text


def test_geocode_falls_back_to_open_meteo_when_nominatim_fails(monkeypatch):
    from mabonx import geocode

    geocode._cache.clear()

    def refuse(query):
        raise OSError("blocked")

    monkeypatch.setattr(geocode, "_nominatim", refuse)
    monkeypatch.setattr(geocode, "_get_json", lambda url: {"results": [
        {"name": "Palm Beach Gardens", "latitude": 26.82, "longitude": -80.14, "timezone": "America/New_York",
         "country": "United States", "country_code": "US", "admin1": "Florida"}]})
    place = geocode.lookup("Palm Beach Gardens", "Florida", "United States")
    assert place["tz"] == "America/New_York"
    assert place["label"] == "Palm Beach Gardens, Florida, United States"
