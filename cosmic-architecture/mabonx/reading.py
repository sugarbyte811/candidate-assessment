"""Turn a validated birth into a chart, a Human Design result, numerology, and a PDF."""

from __future__ import annotations

from datetime import date, datetime

from zoneinfo import ZoneInfo

from . import hd
from .astrology import chart_at, chart_unknown, local_day_bounds
from .geocode import offset_label
from .numerology import compute as compute_numbers
from .report import render_pdf

MONTHS = [
    "", "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]


def format_clock(hour: int, minute: int) -> str:
    suffix = "AM" if hour < 12 else "PM"
    hour12 = hour % 12 or 12
    return f"{hour12}:{minute:02d} {suffix}"


def short_place(label: str) -> str:
    parts = [part.strip() for part in label.split(",") if part.strip()]
    if len(parts) > 3:
        return ", ".join([parts[0], parts[-2], parts[-1]])
    return ", ".join(parts)


def build_reading(
    *,
    full_name: str,
    preferred: str,
    year: int,
    month: int,
    day: int,
    hour: int | None,
    minute: int | None,
    time_known: bool,
    place_label: str,
    lat: float,
    lon: float,
    tz_name: str,
    today: date | None = None,
) -> dict:
    today = today or date.today()
    tz = ZoneInfo(tz_name)
    if time_known:
        moment = datetime(year, month, day, hour or 0, minute or 0, tzinfo=tz)
        chart = chart_at(moment, lat, lon, time_known=True)
        raw = hd.from_moments({"birth": {"personality": chart["hd"]["personality"], "design": chart["hd"]["design"]}})
        design = hd.combine([raw["birth"]], time_known=True)
        when = f"{MONTHS[month]} {day}, {year}, {format_clock(hour or 0, minute or 0)}"
        stamp = moment
    else:
        start, end, noon = local_day_bounds(year, month, day, tz)
        chart = chart_unknown(start, end, noon, lat, lon)
        span = chart["span"]
        raw = hd.from_moments({
            key: {"personality": span[key]["personality"], "design": span[key]["design"]}
            for key in ("start", "noon", "end")
        })
        design = hd.combine([raw["start"], raw["noon"], raw["end"]], time_known=False)
        when = f"{MONTHS[month]} {day}, {year} · birth time unknown"
        stamp = noon
    numbers = compute_numbers(full_name, year, month, day, today=today)
    sun = chart["positions"]["Sun"]
    return {
        "full_name": full_name,
        "preferred": preferred,
        "year": year,
        "month": month,
        "day": day,
        "time_known": time_known,
        "when_label": when,
        "place_label": short_place(place_label),
        "tz_label": offset_label(tz_name, stamp),
        "chart": chart,
        "hd": design,
        "num": numbers,
        "sun_sign": " or ".join(sun["signs"]) if len(sun.get("signs") or []) > 1 else sun["sign"],
    }


def build_pdf(reading: dict) -> bytes:
    return render_pdf(reading)
