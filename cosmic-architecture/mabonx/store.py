"""Saved submissions: SQLite for the details, plain files for the PDFs.

Everything here is best effort for the taker. save_submission never raises, so a
database or disk problem cannot break a report.
"""

from __future__ import annotations

import logging
import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

log = logging.getLogger("mabonx")

COLUMNS = (
    "id", "created_at", "token", "full_name", "preferred", "email", "birth_date",
    "birth_time", "city", "state", "country", "consent", "email_status",
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS submissions (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at TEXT NOT NULL,
  token TEXT NOT NULL,
  full_name TEXT NOT NULL,
  preferred TEXT NOT NULL,
  email TEXT NOT NULL,
  birth_date TEXT NOT NULL,
  birth_time TEXT NOT NULL,
  city TEXT NOT NULL,
  state TEXT NOT NULL,
  country TEXT NOT NULL,
  consent INTEGER NOT NULL,
  email_status TEXT NOT NULL,
  pdf_file TEXT
);
CREATE INDEX IF NOT EXISTS submissions_created ON submissions (created_at DESC);
"""


def data_dir() -> Path:
    return Path(os.environ.get("DATA_DIR") or "./data").resolve()


def _connect() -> sqlite3.Connection:
    root = data_dir()
    root.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(root / "mabonx.db"), timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA busy_timeout = 10000")
    conn.executescript(_SCHEMA)
    return conn


def save_submission(
    *, token: str, full_name: str, preferred: str, email: str, birth_date: str,
    birth_time: str, city: str, state: str, country: str, consent: bool,
    email_status: str, pdf: bytes,
) -> int | None:
    """Store one finished report. Returns the new id, or None if anything failed."""
    try:
        conn = _connect()
        try:
            created = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            cur = conn.execute(
                "INSERT INTO submissions (created_at, token, full_name, preferred, email, birth_date,"
                " birth_time, city, state, country, consent, email_status)"
                " VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (created, token, full_name, preferred, email, birth_date, birth_time, city,
                 state, country, 1 if consent else 0, email_status),
            )
            row_id = int(cur.lastrowid)
            pdf_dir = data_dir() / "pdfs"
            pdf_dir.mkdir(parents=True, exist_ok=True)
            name = f"{row_id}.pdf"
            tmp = pdf_dir / f"{name}.tmp"
            tmp.write_bytes(pdf)
            os.replace(tmp, pdf_dir / name)
            conn.execute("UPDATE submissions SET pdf_file = ? WHERE id = ?", (name, row_id))
            conn.commit()
            return row_id
        finally:
            conn.close()
    except Exception as exc:  # never break the taker's report
        log.error("submission save failed: %s", type(exc).__name__)
        return None


def _like(text: str) -> str:
    return "%" + text.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


def count(query: str = "") -> int:
    conn = _connect()
    try:
        if query:
            like = _like(query)
            row = conn.execute(
                "SELECT COUNT(*) FROM submissions WHERE full_name LIKE ? ESCAPE '\\'"
                " OR preferred LIKE ? ESCAPE '\\' OR email LIKE ? ESCAPE '\\'",
                (like, like, like),
            ).fetchone()
        else:
            row = conn.execute("SELECT COUNT(*) FROM submissions").fetchone()
        return int(row[0])
    finally:
        conn.close()


def search(query: str = "", limit: int = 50, offset: int = 0) -> list[dict]:
    """Newest first. Matches name, preferred name, or email."""
    conn = _connect()
    try:
        cols = ", ".join(COLUMNS)
        if query:
            like = _like(query)
            rows = conn.execute(
                f"SELECT {cols} FROM submissions WHERE full_name LIKE ? ESCAPE '\\'"
                " OR preferred LIKE ? ESCAPE '\\' OR email LIKE ? ESCAPE '\\'"
                " ORDER BY id DESC LIMIT ? OFFSET ?",
                (like, like, like, limit, offset),
            ).fetchall()
        else:
            rows = conn.execute(
                f"SELECT {cols} FROM submissions ORDER BY id DESC LIMIT ? OFFSET ?", (limit, offset)
            ).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def get(row_id: int) -> dict | None:
    conn = _connect()
    try:
        row = conn.execute(f"SELECT {', '.join(COLUMNS)}, pdf_file FROM submissions WHERE id = ?", (row_id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def pdf_path(row_id: int) -> Path | None:
    item = get(row_id)
    if not item or not item.get("pdf_file"):
        return None
    path = data_dir() / "pdfs" / Path(item["pdf_file"]).name
    return path if path.is_file() else None
