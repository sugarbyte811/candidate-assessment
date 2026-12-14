"""Saved submissions, admin login, search, PDF re-download, and CSV."""

import csv
import io
import re

import pytest

import app as web
from mabonx import admin, store

from test_app import _csrf, _jane, client  # noqa: F401  (client fixture)


@pytest.fixture(autouse=True)
def fast_admin(monkeypatch):
    monkeypatch.setattr(admin, "FAIL_DELAY", 0)
    admin.reset_limits()


def _submit(client, **extra):
    resp = client.post("/reading", data=_jane(_csrf(client), **extra))
    assert resp.status_code == 303
    return resp


def _login(client, password="open sesame"):
    page = client.get("/admin/login").get_data(as_text=True)
    token = re.search(r'name="csrf" value="([^"]+)"', page).group(1)
    return client.post("/admin/login", data={"csrf": token, "password": password})


def test_submission_is_saved_with_pdf(client):
    resp = _submit(client)
    rows = store.search()
    assert len(rows) == 1
    row = rows[0]
    assert row["full_name"] == "Jane Marie Example"
    assert row["email"] == "jane@example.com"
    assert row["birth_date"] == "1990-06-15"
    assert row["birth_time"] == "16:30"
    assert row["city"] == "West Palm Beach" and row["country"] == "United States"
    assert row["consent"] == 1
    assert row["email_status"] == "skipped"
    assert row["created_at"].endswith("Z")
    assert row["token"] in resp.headers["Location"]
    assert store.pdf_path(row["id"]).read_bytes().startswith(b"%PDF")


def test_unknown_birth_time_is_saved_as_unknown(client):
    _submit(client, unknown_time="on", birth_time="")
    assert store.search()[0]["birth_time"] == "unknown"


def test_failed_validation_is_not_saved(client):
    client.post("/reading", data=_jane(_csrf(client), consent=""))
    assert store.count() == 0


def test_save_failure_never_breaks_the_report(client, monkeypatch, tmp_path):
    blocker = tmp_path / "blocker"
    blocker.write_text("a file, not a folder")
    monkeypatch.setenv("DATA_DIR", str(blocker / "data"))
    resp = client.post("/reading", data=_jane(_csrf(client)))
    assert resp.status_code == 303
    token = resp.headers["Location"].rsplit("/", 1)[1]
    assert client.get(f"/reading/{token}/download").status_code == 200


def test_admin_is_404_without_password(client):
    assert client.get("/admin/").status_code == 404
    assert client.get("/admin/login").status_code == 404
    assert client.get("/admin/export.csv").status_code == 404


def test_admin_requires_login(client, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "open sesame")
    _submit(client)
    for path in ("/admin/", "/admin/1", "/admin/1/pdf", "/admin/export.csv"):
        resp = client.get(path)
        assert resp.status_code == 302 and "/admin/login" in resp.headers["Location"]


def test_admin_login_wrong_password_and_missing_csrf(client, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "open sesame")
    assert _login(client, "nope").status_code == 401
    assert client.get("/admin/").status_code == 302
    assert client.post("/admin/login", data={"password": "open sesame"}).status_code == 400
    assert client.get("/admin/").status_code == 302


def test_admin_lockout_after_repeated_failures(client, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "open sesame")
    for _ in range(admin.IP_FAIL_LIMIT):
        assert _login(client, "bad").status_code == 401
    assert _login(client, "open sesame").status_code == 429


def test_admin_list_search_detail_pdf(client, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "open sesame")
    _submit(client)
    _submit(client, full_name="Zed Quinn Other", preferred="Zed", email="zed@example.com")
    assert _login(client).status_code == 303
    page = client.get("/admin/")
    text = page.get_data(as_text=True)
    assert page.status_code == 200
    assert text.index("Zed Quinn Other") < text.index("Jane Marie Example")  # newest first
    assert "noindex" in page.headers["X-Robots-Tag"]
    assert "no-store" in page.headers["Cache-Control"]
    found = client.get("/admin/?q=zed@").get_data(as_text=True)
    assert "Zed Quinn Other" in found and "Jane Marie Example" not in found
    assert "Jane Marie Example" in client.get("/admin/?q=jane").get_data(as_text=True)
    assert "Nothing here yet" in client.get("/admin/?q=%25").get_data(as_text=True)
    assert "1990-06-15" in client.get("/admin/1").get_data(as_text=True)
    pdf = client.get("/admin/1/pdf")
    assert pdf.status_code == 200 and pdf.data.startswith(b"%PDF")
    assert client.get("/admin/999").status_code == 404


def test_admin_csv_export(client, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "open sesame")
    _submit(client)
    _submit(client, full_name="Zed Quinn Other", preferred="Zed", email="zed@example.com")
    _login(client)
    resp = client.get("/admin/export.csv")
    assert resp.status_code == 200
    assert resp.mimetype == "text/csv"
    assert "attachment" in resp.headers["Content-Disposition"]
    rows = list(csv.reader(io.StringIO(resp.get_data(as_text=True))))
    assert rows[0] == list(store.COLUMNS)
    assert len(rows) == 3
    assert rows[1][3] == "Zed Quinn Other"
    filtered = list(csv.reader(io.StringIO(client.get("/admin/export.csv?q=jane").get_data(as_text=True))))
    assert len(filtered) == 2


def test_csv_neutralizes_formulas():
    assert admin._cell("=SUM(A1)") == "'=SUM(A1)"
    assert admin._cell("@x") == "'@x"
    assert admin._cell("1990-06-15") == "1990-06-15"


def test_logout(client, monkeypatch):
    monkeypatch.setenv("ADMIN_PASSWORD", "open sesame")
    _login(client)
    page = client.get("/admin/").get_data(as_text=True)
    token = re.search(r'name="csrf" value="([^"]+)"', page).group(1)
    assert client.post("/admin/logout", data={}).status_code == 400
    assert client.post("/admin/logout", data={"csrf": token}).status_code == 303
    assert client.get("/admin/").status_code == 302
