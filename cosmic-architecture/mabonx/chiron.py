"""Geocentric tropical longitude of 2060 Chiron from a cached JPL Horizons table.

The table is geocentric ecliptic longitude of date at 00:00 UT every 2 days,
1900-01-01 through 2041-01-01. Runtime never calls Horizons. Dates outside the
table return None so the report can omit Chiron instead of guessing.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

_PATH = Path(__file__).resolve().parent.parent / "ephemeris" / "chiron.json"


@lru_cache(maxsize=1)
def _table():
    data = json.loads(_PATH.read_text())
    epoch = datetime.fromisoformat(data["epoch"]).replace(tzinfo=timezone.utc)
    return epoch, int(data["step_days"]), data["lons"]


def _angdiff(a: float, b: float) -> float:
    return (b - a + 180.0) % 360.0 - 180.0


def longitude(moment: datetime) -> float | None:
    """Ecliptic longitude in degrees, or None if the date is outside the table."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    else:
        moment = moment.astimezone(timezone.utc)
    epoch, step, lons = _table()
    days = (moment - epoch).total_seconds() / 86400.0
    if days < 0 or not lons:
        return None
    i = int(days // step)
    if i >= len(lons) - 1:
        return None
    frac = (days - i * step) / step
    delta = _angdiff(lons[i], lons[i + 1])
    return (lons[i] + delta * frac) % 360.0


def is_retrograde(moment: datetime) -> bool | None:
    """True when longitude decreases over the next day. None if unknown."""
    from datetime import timedelta

    now = longitude(moment)
    later = longitude(moment + timedelta(days=1))
    if now is None or later is None:
        return None
    return _angdiff(now, later) < 0
