"""Birth-place lookup with OpenStreetMap Nominatim and the IANA time zone database.

Results are cached in memory only. The historical UTC offset comes from the
system time zone data via zoneinfo, so a June birth in New York is EDT even
when the server clock says December.
"""

from __future__ import annotations

import json
import logging
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime

from timezonefinder import TimezoneFinder
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

log = logging.getLogger("mabonx")
USER_AGENT = "MabonxCosmicArchitecture/1.0 (https://mabonx.com; self-discovery report)"
_cache: dict[str, tuple[float, dict | None]] = {}
_lock = threading.Lock()
_last_request = 0.0
_tf = None
_tf_lock = threading.Lock()


class PlaceNotFound(Exception):
    pass


class PlaceLookupError(Exception):
    pass


def _finder() -> TimezoneFinder:
    global _tf
    with _tf_lock:
        if _tf is None:
            _tf = TimezoneFinder()
        return _tf


def _pace():
    global _last_request
    with _lock:
        wait = 1.05 - (time.time() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.time()


def _cache_get(key: str):
    hit = _cache.get(key)
    if not hit:
        return None, False
    expires, value = hit
    if expires < time.time():
        _cache.pop(key, None)
        return None, False
    return value, True


def _cache_put(key: str, value, ttl: float):
    if len(_cache) > 300:
        _cache.clear()
    _cache[key] = (time.time() + ttl, value)


def _get_json(url: str):
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(request, timeout=12) as response:
        return json.loads(response.read().decode())


def _nominatim(query: str):
    params = urllib.parse.urlencode({"q": query, "format": "jsonv2", "addressdetails": 1, "limit": 5})
    _pace()
    return _get_json("https://nominatim.openstreetmap.org/search?" + params)


def _open_meteo(city: str, state: str, country: str, query: str, key: str) -> dict:
    """Backup lookup when Nominatim refuses the server. It also returns the IANA time zone."""
    params = urllib.parse.urlencode({"name": (city or "").strip(), "count": 10, "language": "en", "format": "json"})
    try:
        payload = _get_json("https://geocoding-api.open-meteo.com/v1/search?" + params)
    except Exception as exc:
        log.error("open-meteo failed: %s: %s", type(exc).__name__, " ".join(str(exc).split())[:120])
        raise PlaceLookupError("place lookup failed") from exc
    results = payload.get("results") or []
    if not results:
        _cache_put(key, None, 120)
        raise PlaceNotFound(query)
    want_state = (state or "").strip().casefold()
    want_country = (country or "").strip().casefold()

    def score(item):
        points = 0
        if want_country and want_country in (str(item.get("country") or "").casefold(), str(item.get("country_code") or "").casefold()):
            points += 2
        if want_state and want_state == str(item.get("admin1") or "").casefold():
            points += 1
        return points

    chosen = max(results, key=score)
    try:
        lat = float(chosen["latitude"])
        lon = float(chosen["longitude"])
        tz_name = chosen.get("timezone") or _finder().timezone_at(lat=lat, lng=lon)
        ZoneInfo(tz_name)
    except Exception as exc:
        raise PlaceLookupError("time zone lookup failed") from exc
    label = ", ".join(str(chosen[k]) for k in ("name", "admin1", "country") if chosen.get(k)) or query
    result = {"lat": lat, "lon": lon, "label": label, "tz": tz_name, "query": query}
    _cache_put(key, result, 60 * 60 * 24)
    return dict(result)


def place_from_selection(city: str, state: str, country: str, latitude, longitude, timezone) -> dict | None:
    """Use coordinates the browser already chose. None means fall back to lookup."""
    lat_raw = "" if latitude is None else str(latitude).strip()
    lon_raw = "" if longitude is None else str(longitude).strip()
    tz_name = "" if timezone is None else str(timezone).strip()
    if not lat_raw and not lon_raw and not tz_name:
        return None
    if not lat_raw or not lon_raw or not tz_name:
        return None
    try:
        lat = float(lat_raw)
        lon = float(lon_raw)
    except ValueError:
        return None
    if not (-90.0 <= lat <= 90.0) or not (-180.0 <= lon <= 180.0):
        return None
    if len(tz_name) > 80:
        return None
    try:
        ZoneInfo(tz_name)
    except ZoneInfoNotFoundError:
        return None
    parts = [p.strip() for p in (city, state, country) if p and str(p).strip()]
    label = ", ".join(parts)
    return {"lat": lat, "lon": lon, "label": label, "tz": tz_name, "query": label}


def lookup(city: str, state: str, country: str) -> dict:
    parts = [p.strip() for p in (city, state, country) if p and p.strip()]
    query = ", ".join(parts)
    key = query.casefold()
    cached, ok = _cache_get(key)
    if ok:
        if cached is None:
            raise PlaceNotFound(query)
        return dict(cached)

    params = urllib.parse.urlencode({
        "q": query,
        "format": "jsonv2",
        "addressdetails": 1,
        "limit": 5,
    })
    try:
        payload = _nominatim(query)
    except Exception as exc:
        log.error("nominatim failed: %s: %s", type(exc).__name__, " ".join(str(exc).split())[:120])
        return _open_meteo(city, state, country, query, key)
    if not payload:
        _cache_put(key, None, 120)
        raise PlaceNotFound(query)

    chosen = payload[0]
    for item in payload:
        addr = item.get("address") or {}
        if country and country.casefold() in json.dumps(addr).casefold():
            chosen = item
            break
    try:
        lat = float(chosen["lat"])
        lon = float(chosen["lon"])
    except (KeyError, TypeError, ValueError) as exc:
        raise PlaceLookupError("place lookup failed") from exc
    tz_name = _finder().timezone_at(lat=lat, lng=lon)
    if not tz_name:
        raise PlaceLookupError("time zone lookup failed")
    try:
        ZoneInfo(tz_name)
    except ZoneInfoNotFoundError as exc:
        raise PlaceLookupError("time zone lookup failed") from exc
    label = chosen.get("display_name") or query
    result = {"lat": lat, "lon": lon, "label": label, "tz": tz_name, "query": query}
    _cache_put(key, result, 60 * 60 * 24)
    return dict(result)


def offset_label(tz_name: str, moment: datetime) -> str:
    tz = ZoneInfo(tz_name)
    aware = moment.replace(tzinfo=tz) if moment.tzinfo is None else moment.astimezone(tz)
    offset = aware.utcoffset()
    if offset is None:
        return tz_name
    total = int(offset.total_seconds())
    sign = "+" if total >= 0 else "-"
    total = abs(total)
    hours, minutes = divmod(total // 60, 60)
    abbr = aware.tzname() or ""
    minute = f":{minutes:02d}" if minutes else ""
    extra = f" ({abbr}, UTC{sign}{hours}{minute})" if abbr else f" (UTC{sign}{hours}{minute})"
    return tz_name + extra
