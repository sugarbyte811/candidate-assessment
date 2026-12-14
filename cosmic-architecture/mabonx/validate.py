"""Form checks. Messages stay friendly and do not echo secrets."""

from __future__ import annotations

import re
import unicodedata
from datetime import date, datetime

from .numerology import name_words

_NAME = re.compile(r"^[\w\s.'’-]+$", re.UNICODE)
_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class FormError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        self.message = message


def _clean(value: str, limit: int) -> str:
    text = unicodedata.normalize("NFKC", value or "").strip()
    text = re.sub(r"\s+", " ", text)
    return text[:limit]


def _person_name(value: str, label: str, *, require_two: bool) -> str:
    text = _clean(value, 80)
    if not text or not any(ch.isalpha() for ch in text):
        raise FormError(f"Please add your {label}.")
    if not _NAME.match(text):
        raise FormError(f"Please use letters in your {label}.")
    if require_two and len(name_words(text)) < 2:
        raise FormError("Please include your first and last name at birth, plus a middle name if you have one.")
    if not name_words(text):
        raise FormError(f"Please use letters in your {label}.")
    return text


def parse_form(data: dict, *, today: date | None = None) -> dict:
    today = today or date.today()
    if (data.get("website") or "").strip():
        raise FormError("Please try the form again.")
    full_name = _person_name(data.get("full_name", ""), "full name at birth", require_two=True)
    preferred = _person_name(data.get("preferred", ""), "preferred first name", require_two=False)
    try:
        born = datetime.strptime(_clean(data.get("birth_date", ""), 10), "%Y-%m-%d").date()
    except ValueError as exc:
        raise FormError("That birth date doesn’t look right.") from exc
    if born.year < 1900 or born > today:
        raise FormError("Please use a birth date between 1900 and today.")
    unknown = str(data.get("unknown_time", "")).lower() in {"1", "on", "true", "yes"}
    hour = minute = None
    if not unknown:
        clock = _clean(data.get("birth_time", ""), 8)
        try:
            parsed = datetime.strptime(clock, "%H:%M")
        except ValueError:
            try:
                parsed = datetime.strptime(clock, "%H:%M:%S")
            except ValueError as exc:
                raise FormError("Add a birth time, or check the box if you don’t know it.") from exc
        hour, minute = parsed.hour, parsed.minute
    city = _clean(data.get("city", ""), 60)
    state = _clean(data.get("state", ""), 60)
    country = _clean(data.get("country", ""), 60)
    if len(city) < 2 or not any(ch.isalpha() for ch in city):
        raise FormError("Please add the city where you were born.")
    if len(country) < 2 or not any(ch.isalpha() for ch in country):
        raise FormError("Please add the country where you were born.")
    email = _clean(data.get("email", ""), 120)
    if not _EMAIL.match(email):
        raise FormError("That email doesn’t look quite right.")
    if str(data.get("consent", "")).lower() not in {"1", "on", "true", "yes"}:
        raise FormError("Please confirm this reading is for entertainment and self reflection, and that a copy is sent to Mabonx and kept there.")
    return {
        "full_name": full_name,
        "preferred": preferred,
        "year": born.year,
        "month": born.month,
        "day": born.day,
        "hour": hour,
        "minute": minute,
        "time_known": not unknown,
        "city": city,
        "state": state,
        "country": country,
        "email": email,
    }
