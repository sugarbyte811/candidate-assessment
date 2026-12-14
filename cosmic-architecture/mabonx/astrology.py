"""Tropical zodiac positions and Placidus houses.

Planets use Astronomy Engine (MIT). The true node, mean node, and mean Black
Moon Lilith follow the same formulas as the Mabonx prototype. Chiron comes
from the cached Horizons table. Houses are Placidus and are omitted, not
guessed, when the birth time is unknown or the latitude is too high for the
iteration to settle.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone

import astronomy as A
from astronomy import Body, Time

from .chiron import is_retrograde as chiron_retro
from .chiron import longitude as chiron_longitude

SIGNS = [
    "Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
    "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces",
]
PLANETS = [
    "Sun", "Moon", "Mercury", "Venus", "Mars",
    "Jupiter", "Saturn", "Uranus", "Neptune", "Pluto",
]
BODIES = {
    "Sun": Body.Sun, "Mercury": Body.Mercury, "Venus": Body.Venus, "Mars": Body.Mars,
    "Jupiter": Body.Jupiter, "Saturn": Body.Saturn, "Uranus": Body.Uranus,
    "Neptune": Body.Neptune, "Pluto": Body.Pluto,
}
ELEMENT = {0: "Fire", 1: "Earth", 2: "Air", 3: "Water"}
MODALITY = {0: "Cardinal", 1: "Fixed", 2: "Mutable"}


def n360(x: float) -> float:
    return x % 360.0


def sdiff(a: float, b: float) -> float:
    return (a - b + 180.0) % 360.0 - 180.0


def sign_of(lon: float) -> str:
    return SIGNS[int(n360(lon) // 30)]


def deg_in_sign(lon: float) -> float:
    return n360(lon) % 30.0


def to_time(moment: datetime) -> Time:
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    else:
        moment = moment.astimezone(timezone.utc)
    return Time.Make(moment.year, moment.month, moment.day, moment.hour, moment.minute, moment.second + moment.microsecond / 1e6)


def _ecliptic(body: str, t: Time):
    if body == "Moon":
        vec = A.GeoMoon(t)
    else:
        vec = A.GeoVector(BODIES[body], t, True)
    return A.RotateVector(A.Rotation_EQJ_ECT(t), vec)


def longitude_of(body: str, t: Time) -> float:
    sphere = A.SphereFromVector(_ecliptic(body, t))
    return n360(sphere.lon)


def daily_motion(body: str, t: Time) -> float:
    return sdiff(longitude_of(body, t.AddDays(0.5)), longitude_of(body, t.AddDays(-0.5)))


def _centuries(t: Time) -> float:
    return t.tt / 36525.0


def mean_node(t: Time) -> float:
    T = _centuries(t)
    return n360(125.0445479 - 1934.1362891 * T + 0.0020754 * T * T + T**3 / 467441 - T**4 / 60616000)


def mean_lilith(t: Time) -> float:
    T = _centuries(t)
    peri = 83.3532465 + 4069.0137287 * T - 0.0103200 * T * T - T**3 / 80053 + T**4 / 18999000
    return n360(peri + 180.0)


def true_node(t: Time) -> float:
    dt = 1.0 / 1440.0
    r0 = _ecliptic("Moon", t)
    r1 = _ecliptic("Moon", t.AddDays(dt))
    r_1 = _ecliptic("Moon", t.AddDays(-dt))
    p = (r0.x, r0.y, r0.z)
    v = ((r1.x - r_1.x) / (2 * dt), (r1.y - r_1.y) / (2 * dt), (r1.z - r_1.z) / (2 * dt))
    n = (p[1] * v[2] - p[2] * v[1], p[2] * v[0] - p[0] * v[2], p[0] * v[1] - p[1] * v[0])
    return n360(math.degrees(math.atan2(n[0], -n[1])))


def obliquity(t: Time) -> float:
    T = _centuries(t)
    return 23.4392911 - 0.0130042 * T - 1.64e-7 * T * T


def houses_placidus(t: Time, lat: float, lon: float) -> dict | None:
    """Placidus cusps. None when the iteration cannot settle (high latitude)."""
    if abs(lat) > 66.0:
        return None
    try:
        gast = A.SiderealTime(t) * 15.0
        ramc = n360(gast + lon)
        e = obliquity(t)
        er = math.radians(e)
        ph = math.radians(lat)

        def lam_from_ra(ra: float) -> float:
            return n360(math.degrees(math.atan2(
                math.sin(math.radians(ra)),
                math.cos(math.radians(ra)) * math.cos(er),
            )))

        mc = lam_from_ra(ramc)

        def asc_of(ramc_: float, phi: float) -> float:
            r = math.radians(ramc_)
            y = math.cos(r)
            x = -(math.sin(r) * math.cos(er) + math.tan(phi) * math.sin(er))
            return n360(math.degrees(math.atan2(y, x)))

        asc = asc_of(ramc, ph)
        vtx = asc_of(n360(ramc + 180.0), math.radians(90.0 - lat))

        def cusp(frac: float, above: bool) -> float:
            ra = ramc + 30 if above else ramc + 150
            for _ in range(40):
                lam = math.radians(lam_from_ra(ra))
                dec = math.asin(math.sin(er) * math.sin(lam))
                ad = math.degrees(math.asin(max(-1.0, min(1.0, math.tan(ph) * math.tan(dec)))))
                if above:
                    dsa = 90 + ad
                    ra = ramc + frac * dsa
                else:
                    nsa = 90 - ad
                    ra = ramc + 180 - frac * nsa
            return lam_from_ra(ra)

        c11 = cusp(1 / 3, True)
        c12 = cusp(2 / 3, True)
        c2 = cusp(2 / 3, False)
        c3 = cusp(1 / 3, False)
        cusps = [
            asc, c2, c3, n360(mc + 180), n360(c11 + 180), n360(c12 + 180),
            n360(asc + 180), n360(c2 + 180), n360(c3 + 180), mc, c11, c12,
        ]
        if any(math.isnan(c) for c in cusps):
            return None
        return {"cusps": cusps, "asc": asc, "mc": mc, "ramc": ramc, "vertex": vtx, "obliq": e}
    except (ValueError, ZeroDivisionError, OverflowError):
        return None


def house_of(lon: float, cusps: list[float]) -> int:
    for i in range(12):
        a = cusps[i]
        b = cusps[(i + 1) % 12]
        if (lon - a) % 360.0 < (b - a) % 360.0:
            return i + 1
    return 12


def design_time(t: Time) -> Time:
    """Moment when the Sun was 88 degrees of longitude earlier."""
    sun = longitude_of("Sun", t)
    target = n360(sun - 88.0)
    lo = t.AddDays(-100)
    hi = t.AddDays(-80)
    for _ in range(60):
        mid = lo.AddDays((hi.ut - lo.ut) / 2)
        if sdiff(longitude_of("Sun", mid), target) > 0:
            hi = mid
        else:
            lo = mid
    return lo.AddDays((hi.ut - lo.ut) / 2)


def hd_longitudes(t: Time) -> dict[str, float]:
    p = {name: longitude_of(name, t) for name in PLANETS}
    p["Earth"] = n360(p["Sun"] + 180.0)
    p["North Node"] = true_node(t)
    p["South Node"] = n360(p["North Node"] + 180.0)
    return p


def _point(lon: float, retro: bool, cusps, uncertain: bool = False, signs=None) -> dict:
    return {
        "lon": lon,
        "retro": retro,
        "sign": sign_of(lon) if signs is None else signs[0],
        "signs": signs or [sign_of(lon)],
        "deg": deg_in_sign(lon),
        "house": house_of(lon, cusps) if cusps is not None else None,
        "uncertain": uncertain,
    }


def _balance(positions: dict, keys: list[str]) -> tuple[dict, dict, dict]:
    elements = {"Fire": 0, "Earth": 0, "Air": 0, "Water": 0}
    modalities = {"Cardinal": 0, "Fixed": 0, "Mutable": 0}
    by_sign: dict[str, list[str]] = {}
    by_house: dict[int, list[str]] = {}
    for key in keys:
        item = positions.get(key)
        if not item or item.get("uncertain") and len(item.get("signs") or []) > 1:
            continue
        idx = SIGNS.index(item["sign"])
        elements[ELEMENT[idx % 4]] += 1
        modalities[MODALITY[idx % 3]] += 1
        if key != "Rising":
            by_sign.setdefault(item["sign"], []).append(key)
            if item["house"]:
                by_house.setdefault(item["house"], []).append(key)
    stellium = {
        "signs": {k: v for k, v in by_sign.items() if len(v) >= 3},
        "houses": {k: v for k, v in by_house.items() if len(v) >= 3},
    }
    return elements, modalities, stellium


def chart_at(moment: datetime, lat: float, lon: float, *, time_known: bool) -> dict:
    """Full sky for one instant. Rising and houses are included only when time_known."""
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    t = to_time(moment)
    houses = houses_placidus(t, lat, lon) if time_known else None
    cusps = houses["cusps"] if houses else None
    positions = {}
    for name in PLANETS:
        lon_v = longitude_of(name, t)
        retro = daily_motion(name, t) < 0 and name not in ("Sun", "Moon")
        positions[name] = _point(lon_v, retro, cusps)
    positions["North Node"] = _point(true_node(t), False, cusps)
    positions["Lilith"] = _point(mean_lilith(t), False, cusps)
    chiron = chiron_longitude(moment)
    chiron_rx = chiron_retro(moment) if chiron is not None else None
    if chiron is not None and chiron_rx is not None:
        positions["Chiron"] = _point(chiron, chiron_rx, cusps)
    if houses:
        positions["Rising"] = _point(houses["asc"], False, cusps)
        positions["Midheaven"] = _point(houses["mc"], False, cusps)
        sun_house = positions["Sun"]["house"]
        day = sun_house is not None and sun_house >= 7
        if day:
            pof = n360(houses["asc"] + positions["Moon"]["lon"] - positions["Sun"]["lon"])
        else:
            pof = n360(houses["asc"] + positions["Sun"]["lon"] - positions["Moon"]["lon"])
        positions["Part of Fortune"] = _point(pof, False, cusps)
        positions["Vertex"] = _point(houses["vertex"], False, cusps)
    design = design_time(t)
    count_keys = PLANETS + (["Rising"] if houses else [])
    elements, modalities, stellium = _balance(positions, count_keys)
    return {
        "time_known": time_known,
        "positions": positions,
        "houses": houses,
        "elements": elements,
        "modalities": modalities,
        "stellium": stellium,
        "hd": {
            "personality": hd_longitudes(t),
            "design": hd_longitudes(design),
            "design_ut": design.ut,
            "design_iso": str(design),
        },
    }


def chart_unknown(day_start: datetime, day_end: datetime, noon: datetime, lat: float, lon: float) -> dict:
    """Sky when the birth time is unknown.

    Signs that change between the start and end of the local civil day are
    marked uncertain. Rising and houses are omitted.
    """
    noon_chart = chart_at(noon, lat, lon, time_known=False)
    start = chart_at(day_start, lat, lon, time_known=False)
    end = chart_at(day_end, lat, lon, time_known=False)
    positions = noon_chart["positions"]
    for name, item in list(positions.items()):
        if name not in start["positions"] or name not in end["positions"]:
            continue
        signs = []
        for source in (start, noon_chart, end):
            sign = source["positions"][name]["sign"]
            if sign not in signs:
                signs.append(sign)
        item["signs"] = signs
        item["uncertain"] = len(signs) > 1
        item["house"] = None
        if len(signs) > 1:
            item["sign"] = signs[0]
    elements, modalities, stellium = _balance(positions, PLANETS)
    noon_chart["elements"] = elements
    noon_chart["modalities"] = modalities
    noon_chart["stellium"] = stellium
    noon_chart["time_known"] = False
    noon_chart["span"] = {
        "start": start["hd"],
        "noon": noon_chart["hd"],
        "end": end["hd"],
    }
    return noon_chart


def local_day_bounds(year: int, month: int, day: int, tz) -> tuple[datetime, datetime, datetime]:
    start = datetime(year, month, day, 0, 0, tzinfo=tz)
    end = datetime(year, month, day, 23, 59, tzinfo=tz)
    noon = datetime(year, month, day, 12, 0, tzinfo=tz)
    return start, end, noon


def utc_iso(moment: datetime) -> str:
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
