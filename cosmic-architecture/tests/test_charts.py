"""Golden chart for Jane Example, plus two published reference charts."""

import json
from datetime import date, datetime
from pathlib import Path

from zoneinfo import ZoneInfo

from mabonx.astrology import chart_at, mean_node, sdiff, to_time
from mabonx.numerology import compute
from mabonx.reading import build_reading
from mabonx.report import render_html

FIX = Path(__file__).parent / "fixtures"


def _ang(a, b):
    return abs(sdiff(a, b))


def test_jane_matches_prototype_chart_and_numerology():
    golden = json.loads((FIX / "chart.json").read_text())
    moment = datetime(1990, 6, 15, 16, 30, tzinfo=ZoneInfo("America/New_York"))
    assert moment.astimezone(ZoneInfo("UTC")).strftime("%H:%M") == "20:30"
    chart = chart_at(moment, 26.7153, -80.0534, time_known=True)
    for name, expected in golden["pos"].items():
        if name == "Mean Node":
            continue
        got = chart["positions"][name]
        assert got["sign"] == expected["sign"], name
        assert got["house"] == expected["house"], name
        assert got["retro"] == expected["retro"], name
        # Chiron in the prototype was sampled at 20:00 UT; the birth is 20:30.
        limit = 0.02 if name == "Chiron" else 0.01
        assert _ang(got["lon"], expected["lon"]) < limit, name
    assert mean_node(to_time(moment))
    assert _ang(mean_node(to_time(moment)), golden["pos"]["Mean Node"]["lon"]) < 0.01
    for got, expected in zip(chart["houses"]["cusps"], golden["houses"]["cusps"]):
        assert _ang(got, expected) < 0.01
    assert chart["hd"]["design_iso"] == golden["design_date"]
    numbers = compute("Jane Marie Example", 1990, 6, 15, today=date(2026, 12, 13), py_years=range(2026, 2035))
    expected_numbers = json.loads((FIX / "num.json").read_text())
    for key, expected in expected_numbers.items():
        got = numbers[key]
        if key in {"digits", "py"}:
            got = {str(k): v for k, v in got.items()}
        assert got == expected, key


def test_jane_human_design_matches_prototype():
    from mabonx import hd

    golden_chart = json.loads((FIX / "chart.json").read_text())
    golden = json.loads((FIX / "hd.json").read_text())
    moment = datetime(1990, 6, 15, 16, 30, tzinfo=ZoneInfo("America/New_York"))
    chart = chart_at(moment, 26.7153, -80.0534, time_known=True)
    result = hd.from_moments({"birth": {"personality": chart["hd"]["personality"], "design": chart["hd"]["design"]}})["birth"]
    assert result["type"] == golden["type"] == "Manifestor"
    assert result["authority"] == golden["authority"] == "Emotional"
    assert result["profile"] == golden["profile"] == "2/5"
    assert result["definition"] == golden["definition"] == "Single"
    assert result["strategy"] == "To inform"
    assert result["signature"] == "Peace"
    assert result["notself"] == "Anger"
    assert sorted(result["centers_defined"]) == sorted(golden["centers_defined"])
    assert result["gates"] == golden["gates"]
    assert result["angle"] == golden["angle"]
    assert result["cross"] == golden["cross"]
    channel_pairs = {tuple(sorted(ch["gates"])) for ch in result["channels"]}
    assert channel_pairs == {tuple(sorted(ch["gates"])) for ch in golden["channels"]}
    for side, key in (("personality", "hd_p"), ("design", "hd_d")):
        for name, expected in golden_chart[key].items():
            got = result[side][name]
            assert got["gate"] == expected["gate"], (side, name)
            assert got["line"] == expected["line"], (side, name)
            assert _ang(got["lon"], expected["lon"]) < 0.01


def _expect(sign, degrees, minutes, house, retro=False):
    return {"sign": sign, "deg": degrees + minutes / 60.0, "house": house, "retro": retro}


def _check_published(moment, lat, lon, expected):
    chart = chart_at(moment, lat, lon, time_known=True)
    for name, want in expected.items():
        if name == "ASC":
            got = chart["positions"]["Rising"]
        elif name == "MC":
            got = chart["positions"]["Midheaven"]
        else:
            got = chart["positions"][name]
        assert got["sign"] == want["sign"], name
        assert got["house"] == want["house"], name
        assert got["retro"] == want["retro"], name
        assert abs(got["deg"] - want["deg"]) < 0.2, (name, got["deg"], want["deg"])


def test_barack_obama_against_published_placidus_chart():
    """August 4, 1961, 7:24 PM HST, Kapiolani Hospital.

    Degrees follow the published Placidus chart (astrotheme / Astro-Databank AA,
    also listed by astro-charts). Neptune's longitude matches 8°36' Scorpio and
    is direct in Astronomy Engine.
    """
    moment = datetime(1961, 8, 4, 19, 24, tzinfo=ZoneInfo("Pacific/Honolulu"))
    _check_published(moment, 21.2998, -157.8335, {
        "Sun": _expect("Leo", 12, 33, 6),
        "Moon": _expect("Gemini", 3, 21, 4),
        "Mercury": _expect("Leo", 2, 20, 6),
        "Venus": _expect("Cancer", 1, 47, 5),
        "Mars": _expect("Virgo", 22, 35, 7),
        "Jupiter": _expect("Aquarius", 0, 52, 12, True),
        "Saturn": _expect("Capricorn", 25, 20, 12, True),
        "Uranus": _expect("Leo", 25, 16, 7),
        "Neptune": _expect("Scorpio", 8, 36, 9, False),
        "Pluto": _expect("Virgo", 6, 59, 7),
        "North Node": _expect("Leo", 27, 18, 7),
        "Chiron": _expect("Pisces", 5, 19, 1, True),
        "ASC": _expect("Aquarius", 18, 3, 1),
        "MC": _expect("Scorpio", 28, 53, 10),
    })


def test_princess_diana_against_published_placidus_chart():
    """July 1, 1961, 7:45 PM BST, Sandringham (52°50'N, 0°30'E).

    Degrees follow the published Placidus chart (astrotheme, Rodden rating A).
    """
    moment = datetime(1961, 7, 1, 19, 45, tzinfo=ZoneInfo("Europe/London"))
    _check_published(moment, 52 + 50 / 60, 0.5, {
        "Sun": _expect("Cancer", 9, 40, 7),
        "Moon": _expect("Aquarius", 25, 2, 2),
        "Mercury": _expect("Cancer", 3, 12, 7, True),
        "Venus": _expect("Taurus", 24, 24, 5),
        "Mars": _expect("Virgo", 1, 38, 8),
        "Jupiter": _expect("Aquarius", 5, 5, 2, True),
        "Saturn": _expect("Capricorn", 27, 48, 1, True),
        "Uranus": _expect("Leo", 23, 20, 8),
        "Neptune": _expect("Scorpio", 8, 37, 10, True),
        "Pluto": _expect("Virgo", 6, 2, 8),
        "ASC": _expect("Sagittarius", 18, 24, 1),
        "MC": _expect("Libra", 23, 3, 10),
    })


def test_unknown_time_does_not_invent_rising_or_houses():
    reading = build_reading(
        full_name="Jane Marie Example",
        preferred="Jane",
        year=1990, month=6, day=15,
        hour=None, minute=None, time_known=False,
        place_label="West Palm Beach, Florida, United States",
        lat=26.7153, lon=-80.0534, tz_name="America/New_York",
        today=date(2026, 12, 14),
    )
    assert reading["chart"]["houses"] is None
    assert "Rising" not in reading["chart"]["positions"]
    for item in reading["chart"]["positions"].values():
        assert item["house"] is None
    assert reading["chart"]["positions"]["Moon"]["uncertain"] or reading["hd"]["uncertain"]
    html = render_html(reading)
    assert "needs birth time" in html
    assert "Example data for design preview" not in html
    assert "We do not guess" in html


def test_jane_pdf_is_seven_pages_without_sample_chrome():
    reading = build_reading(
        full_name="Jane Marie Example",
        preferred="Jane",
        year=1990, month=6, day=15, hour=16, minute=30, time_known=True,
        place_label="West Palm Beach, Palm Beach County, Florida, United States",
        lat=26.7153, lon=-80.0534, tz_name="America/New_York",
        today=date(2026, 12, 14),
    )
    html = render_html(reading)
    assert "Mabonx Cosmic Architecture" in html
    assert "Example data for design preview" not in html
    assert "Suggested price" not in html
    assert "https://mabonx.com" in html
    assert "not a prediction" in html
    assert "Manifestor" in html
    assert "Gemini" in html
    from weasyprint import HTML
    from mabonx.report import ROOT

    document = HTML(string=html, base_url=str(ROOT)).render()
    assert len(document.pages) == 7
    pdf = document.write_pdf()
    assert pdf[:5] == b"%PDF-"
