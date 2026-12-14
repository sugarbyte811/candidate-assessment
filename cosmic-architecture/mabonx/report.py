"""Seven-page Cosmic Architecture PDF: cover, Human Design, two astrology pages, three numerology pages."""

from __future__ import annotations

import math
from html import escape
from pathlib import Path

from weasyprint import HTML

from .numerology import reduce_fully
from .textlib import (
    EL_COLOR, HD_AUTH, HD_CENTERS, HD_PROFILE, HD_TYPE, PLANET_GLYPH, PY_TXT,
    SIGN_FILL, SIGN_INK, debt_text, cross_text, in_short, number_text, ordinal, placement_text,
)

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "fonts"
TABLE = [
    "Sun", "Moon", "Rising", "Mercury", "Venus", "Mars", "Jupiter", "Saturn",
    "Uranus", "Neptune", "Pluto", "North Node", "Chiron", "Lilith",
]
CENTER_LABEL = {
    "head": "Head", "ajna": "Ajna", "throat": "Throat", "g": "G Center", "heart": "Heart",
    "solarplexus": "Solar Plexus", "sacral": "Sacral", "spleen": "Spleen", "root": "Root",
}


def e(value) -> str:
    return escape(str(value), quote=True)


def _font_css() -> str:
    def face(family, filename, weight, style="normal"):
        uri = (FONTS / filename).resolve().as_uri()
        return (
            f"@font-face{{font-family:'{family}';src:url('{uri}') format('truetype');"
            f"font-weight:{weight};font-style:{style};}}"
        )
    return "\n".join([
        face("Playfair Display", "PlayfairDisplay-Regular.ttf", 400),
        face("Playfair Display", "PlayfairDisplay-SemiBold.ttf", 600),
        face("Playfair Display", "PlayfairDisplay-Italic.ttf", 400, "italic"),
        face("Jost", "Jost-Regular.ttf", 400),
        face("Jost", "Jost-Medium.ttf", 500),
        face("Jost", "Jost-SemiBold.ttf", 600),
        face("DejaVu Sans", "DejaVuSans.ttf", 400),
    ])


def ornament(size=260, color="#B8894A") -> str:
    c = size / 2
    parts = []
    for r, w in ((0.46, 1.4), (0.40, 0.6), (0.26, 0.8), (0.12, 1.2)):
        parts.append(f'<circle cx="{c}" cy="{c}" r="{size * r}" fill="none" stroke="{color}" stroke-width="{w}"/>')
    for i in range(72):
        a = math.radians(i * 5)
        r1 = size * 0.46
        r2 = size * (0.485 if i % 6 == 0 else 0.472)
        sw = 1.2 if i % 6 == 0 else 0.5
        parts.append(
            f'<line x1="{c + r1 * math.cos(a):.1f}" y1="{c - r1 * math.sin(a):.1f}" '
            f'x2="{c + r2 * math.cos(a):.1f}" y2="{c - r2 * math.sin(a):.1f}" stroke="{color}" stroke-width="{sw}"/>'
        )
    parts.append(
        '<polygon points="%s" fill="%s"/>' % (
            " ".join(
                "%.1f,%.1f" % (
                    c + (size * (0.07 if i % 2 else 0.17)) * math.cos(math.radians(90 + i * 45)),
                    c - (size * (0.07 if i % 2 else 0.17)) * math.sin(math.radians(90 + i * 45)),
                )
                for i in range(8)
            ),
            color,
        )
    )
    return f'<svg width="{size}" height="{size}" viewBox="0 0 {size} {size}">{"".join(parts)}</svg>'


def rising_glyph() -> str:
    return (
        '<svg class="ic" width="18" height="18" viewBox="0 0 24 24" aria-hidden="true">'
        '<path d="M3.2 16.8c2.3-3.4 4.8-5 8.8-5s6.5 1.6 8.8 5" fill="none" stroke="#1F140F" stroke-width="1.7" stroke-linecap="round"/>'
        '<path d="M12 2.8l1.2 2.75 2.95.28-2.25 1.9.72 2.9L12 9.15 9.38 10.63l.72-2.9-2.25-1.9 2.95-.28z" fill="#1F140F"/>'
        "</svg>"
    )


CSS = """
@page { size: 7in 10in; margin: 0.52in 0.58in 0.68in 0.58in; background:#FBF4EC;
  @bottom-left { content:"Mabonx Cosmic Architecture"; font-family:Jost,sans-serif; font-size:6.8pt; color:#8E6430; letter-spacing:.04em; vertical-align:top; padding-top:.14in }
  @bottom-right { content: counter(page) " / " counter(pages); font-family:Jost,sans-serif; font-size:6.8pt; color:#8E6430; vertical-align:top; padding-top:.14in } }
@page cover { margin:0.48in 0.58in 0.68in 0.58in; background:#1F140F;
  @bottom-left { content:"mabonx.com"; color:#B8894A; font-family:Jost,sans-serif; font-size:6.8pt; letter-spacing:0; vertical-align:top; padding-top:.14in }
  @bottom-right { content:""; } }
*{box-sizing:border-box}
html{font-family:Jost,sans-serif; color:#1F140F; font-size:9.3pt; line-height:1.45}
.page{page-break-after:always; break-after:page}
.page:last-child{page-break-after:auto; break-after:auto}
.cover{page:cover; color:#FBF4EC; text-align:center; height:8.55in; position:relative}
.cover .brand{font-size:11pt; letter-spacing:.52em; color:#B8894A; margin-top:.08in; font-weight:500}
.cover .orn{margin:.22in auto 0; width:2.55in}
.cover h1{font-family:'Playfair Display',serif; font-weight:600; font-size:28pt; line-height:1.05; margin:.16in .2in .08in; color:#FBF4EC}
.cover .sub{font-family:'Playfair Display',serif; font-style:italic; font-size:12pt; color:#F3DCC8; margin:.02in .4in .18in}
.cover .inside{margin:.18in .4in 0; text-align:left; border-top:1px solid #5A4331; padding-top:.12in}
.cover .inside div{display:flex; justify-content:space-between; font-size:9pt; color:#F3DCC8; padding:3px 0}
.cover .prep{position:absolute; bottom:0; left:0; right:0; font-size:8.4pt; color:#CDB496; line-height:1.45}
.tabs{margin-bottom:.1in}
.tab{display:inline-block; font-size:6.6pt; letter-spacing:.14em; text-transform:uppercase; padding:3px 9px; border-radius:999px; border:1px solid #D9C3A5; color:#8E6430; margin-right:3px}
.tab.on{background:#1F140F; color:#FBF4EC; border-color:#1F140F}
.kicker{font-size:7.2pt; letter-spacing:.26em; text-transform:uppercase; color:#B8894A; font-weight:500}
h2{font-family:'Playfair Display',serif; font-weight:600; font-size:20pt; line-height:1.12; margin:2px 0 4px}
h3{font-family:'Playfair Display',serif; font-weight:600; font-size:12pt; margin:.12in 0 .04in}
h4{font-size:7.4pt; letter-spacing:.16em; text-transform:uppercase; color:#8E6430; margin:0 0 3px; font-weight:600}
p{margin:0 0 6px}
.lead{font-family:'Playfair Display',serif; font-style:italic; font-size:11pt; color:#4A3529; margin:0 0 8px}
.card{background:#fff; border:1px solid #EADBC8; border-radius:12px; padding:8px 12px; margin-bottom:7px}
.card.gold{background:#F3DCC8; border-color:#E2C3A2}
.row{display:flex; gap:8px}
.row>*{flex:1}
.stat{background:#fff; border:1px solid #EADBC8; border-radius:12px; padding:6px 9px; margin-bottom:6px}
.stat .v{font-family:'Playfair Display',serif; font-size:12pt; font-weight:600; line-height:1.15}
.stat .l{font-size:6.5pt; letter-spacing:.14em; text-transform:uppercase; color:#8E6430}
table.pl{width:100%; border-collapse:separate; border-spacing:0; background:#fff; border:1px solid #EADBC8; border-radius:14px; overflow:hidden}
table.pl th{font-size:7pt; letter-spacing:.2em; text-transform:uppercase; color:#8E6430; text-align:left; padding:8px 12px; border-bottom:1px solid #EADBC8; font-weight:600}
table.pl td{padding:4.5px 12px; border-bottom:1px solid #F3E8DA; vertical-align:middle}
table.pl tr:last-child td{border-bottom:none}
table.pl td.pn{font-size:10.5pt; font-weight:500}
table.pl td.sg{font-size:10.5pt}
table.pl td.hs{font-family:'Playfair Display',serif; font-style:italic; font-size:14pt; color:#1F140F; padding-left:18px}
table.pl th.hs{padding-left:18px}
.pg{font-family:'DejaVu Sans',sans-serif; font-size:13pt; margin-right:6px; vertical-align:middle}
.ball{display:inline-block; width:18px; height:18px; border-radius:50%; text-align:center; line-height:18px; font-family:'DejaVu Sans',sans-serif; font-size:11px; margin-right:7px; vertical-align:middle}
.r{display:inline-block; width:16px; height:16px; border-radius:50%; background:#F4C430; border:1px solid #C99A0B; color:#3A2A00; font-family:Jost,sans-serif; font-weight:700; font-size:8.5px; text-align:center; line-height:14px; margin-left:5px; vertical-align:middle}
.need{font-family:Jost,sans-serif; font-style:normal; font-size:8pt; color:#8E6430; letter-spacing:.01em}
.ic{vertical-align:middle; margin-right:6px}
.bar{height:8px; border-radius:5px; background:#F0E3D2; margin:2px 0 6px}
.bar i{display:block; height:8px; border-radius:5px}
.small{font-size:7.7pt; color:#4A3529}
.muted{color:#6B5546}
.eq{font-size:8.5pt}
.num{font-family:'Playfair Display',serif; font-size:32pt; line-height:.95; font-style:italic}
.letters td{text-align:center; padding:2px 3px; font-size:8pt; border:1px solid #F0E3D2}
.letters td.v{background:#F3DCC8}
.disc{font-size:7pt; color:#6B5546; border-top:1px solid #EADBC8; padding-top:6px; margin-top:8px}
a{color:#8E6430}
"""


def _tabs(active: str) -> str:
    tabs = ["Human Design", "Astrology", "Numerology"]
    return '<div class="tabs">' + "".join(
        f'<span class="tab{" on" if tab == active else ""}">{tab}</span>' for tab in tabs
    ) + "</div>"


def _head(tab, kicker, title, lead) -> str:
    return f'{_tabs(tab)}<div class="kicker">{kicker}</div><h2>{title}</h2><p class="lead">{lead}</p>'


def _page(inner: str) -> str:
    return f'<section class="page">{inner}</section>'


def _card(body: str, title: str | None = None, kind: str = "") -> str:
    heading = f"<h4>{title}</h4>" if title else ""
    return f'<div class="card {kind}">{heading}{body}</div>'


def _stat(label: str, value: str) -> str:
    return f'<div class="stat"><div class="l">{e(label)}</div><div class="v">{e(value)}</div></div>'


def _shown(value, missing="Needs birth time") -> str:
    return missing if value in (None, "") else str(value)


def _ball(sign: str) -> str:
    ink = SIGN_INK.get(sign, "#fff")
    glyph = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"][
        ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"].index(sign)
    ]
    return f'<span class="ball" style="background:{SIGN_FILL[sign]};color:{ink}">{glyph}</span>'


def _sign_bits(item: dict | None, fallback_signs=None) -> str:
    if item is None:
        return '<span class="need">needs birth time</span>'
    signs = item.get("signs") or [item["sign"]]
    if len(signs) > 1:
        return " <span class='muted'>or</span> ".join(f"{_ball(s)}{e(s)}" for s in signs)
    retro = f'<span class="r">R</span>' if item.get("retro") else ""
    return f"{_ball(signs[0])}{e(signs[0])}{retro}"


def _house_cell(item: dict | None, time_known: bool) -> str:
    if not time_known or item is None or item.get("house") is None:
        return '<span class="need">needs birth time</span>'
    return str(item["house"])


def _planet_name(name: str) -> str:
    if name == "Rising":
        return rising_glyph() + "Rising"
    return f'<span class="pg">{PLANET_GLYPH[name]}</span>{e(name)}'


def cover(reading: dict) -> str:
    inside = "".join(
        f"<div><span>{e(a)}</span><span>{e(b)}</span></div>"
        for a, b in (("Human Design", "1 page"), ("Astrology", "2 pages"), ("Numerology", "3 pages"))
    )
    when = reading["when_label"]
    place = reading["place_label"]
    tz = reading["tz_label"]
    birth_name = ""
    if reading["full_name"].casefold() != reading["preferred"].casefold():
        birth_name = f"<br>Birth name {e(reading['full_name'])}"
    return (
        '<section class="page cover"><div class="brand">MABONX</div>'
        f'<div class="orn">{ornament(230)}</div>'
        '<h1>Mabonx Cosmic Architecture</h1>'
        '<div class="sub">A free first look at your energy, your chart, and your numbers.</div>'
        f'<div class="inside">{inside}</div>'
        f'<div class="prep">Prepared for <b>{e(reading["preferred"])}</b>{birth_name}<br>{e(when)}<br>{e(place)}<br>{e(tz)}</div>'
        "</section>"
    )


def _hd_page(reading: dict) -> str:
    hd = reading["hd"]
    known = reading["time_known"]
    title = hd["type"] if hd.get("type") else "Needs a birth time"
    lead = (
        "Human Design maps how your energy is built to work. This is a short summary."
        if known else
        "Without an exact birth time, Human Design can shift. Anything that changes across the day is marked needs birth time. We do not guess."
    )
    stats_l = "".join([
        _stat("Type", _shown(hd.get("type"))),
        _stat("Strategy", _shown(hd.get("strategy"))),
        _stat("Authority", _shown(hd.get("authority"))),
    ])
    stats_r = "".join([
        _stat("Profile", _shown(hd.get("profile"))),
        _stat("Signature", _shown(hd.get("signature"))),
        _stat("Not-self theme", _shown(hd.get("notself"))),
    ])
    body = _head("Human Design", "Human Design · your energy blueprint", title, lead)
    body += f'<div class="row"><div>{stats_l}</div><div>{stats_r}</div></div>'
    if hd.get("centers_defined") is None:
        centers = "Defined centers need a birth time. Open centers do too. The list can change as the Moon moves."
    else:
        defined = ", ".join(CENTER_LABEL[c] for c in hd["centers_defined"]) or "None"
        opened = ", ".join(CENTER_LABEL[c] for c in hd["centers_open"])
        centers = f"<b>Defined:</b> {e(defined)}. <b>Open:</b> {e(opened)}."
    body += _card(f"<p class='small' style='margin:0'>{centers}</p>", "Centers")
    if hd.get("type"):
        meta = HD_TYPE[hd["type"]]
        body += _card(f"<p style='margin:0'>{e(meta['short'])}</p>", f"Your type: {hd['type']}")
    else:
        variants = hd.get("variants") or {}
        types = " or ".join(variants.get("type") or [])
        spread = f" Across this date the type can read as {types}, depending on the exact time." if types else ""
        body += _card(
            "<p style='margin:0'>Human Design uses the sky at a precise moment. The Moon moves quickly, so a missing birth time can change the chart."
            f"{e(spread)} Bring a birth time when you have one.</p>",
            "Needs birth time",
            "gold",
        )
    if hd.get("authority"):
        note = ""
        if not known:
            note = "<p class='small muted' style='margin:6px 0 0'>What stayed steady from the start of the local day to the end is shown. The Moon can still move a gate, so treat this as a sketch.</p>"
        body += _card(f"<p style='margin:0'>{e(HD_AUTH[hd['authority']])}</p>{note}", f"How to decide: {hd['authority']} authority")
    profile_card = ""
    if hd.get("profile"):
        profile_card = _card(
            f"<p class='small' style='margin:0'>{e(HD_PROFILE.get(hd['profile'], ''))}</p>",
            f"Profile {hd['profile']}",
        )
    cross_card = _card(f"<p class='small' style='margin:0'>{e(cross_text(hd))}</p>", "Incarnation cross")
    if profile_card:
        body += f'<div class="row"><div>{profile_card}</div><div>{cross_card}</div></div>'
    else:
        body += cross_card
    if hd.get("type"):
        body += _card(
            f"<p style='margin:0'><b>Try this week:</b> {e(HD_TYPE[hd['type']]['experiment'])}</p>",
            "One small experiment",
            "gold",
        )
    body += '<div class="disc">Human Design is a system for self-reflection, not a scientific or medical tool. Not affiliated with Jovian Archive. Never used for hiring or screening.</div>'
    return _page(body)


def _table(reading: dict) -> str:
    positions = reading["chart"]["positions"]
    known = reading["time_known"]
    rows = ""
    missing_chiron = "Chiron" not in positions
    for name in TABLE:
        if name == "Chiron" and missing_chiron:
            continue
        item = positions.get(name)
        if name == "Rising" and not known:
            sign = '<span class="need">needs birth time</span>'
            house = '<span class="need">needs birth time</span>'
        else:
            sign = _sign_bits(item)
            house = _house_cell(item, known)
            if known and item and item.get("house") is not None:
                house = str(item["house"])
        rows += f'<tr><td class="pn">{_planet_name(name)}</td><td class="sg">{sign}</td><td class="hs">{house}</td></tr>'
    note = "The yellow R marks a retrograde planet. North Node is the true node. Lilith is Black Moon Lilith, the mean lunar apogee. Houses are Placidus."
    if not known:
        note = "Rising and every house need a birth time, so they are left blank on purpose. Planet signs are for local noon. If a sign changes during the day, both signs are shown. We do not guess an ascendant."
    if missing_chiron:
        note += " Chiron is omitted because a reliable position was not available. It is not estimated."
    moon = positions.get("Moon")
    if not known and moon is not None:
        note += " The Moon moves fast, so its degree, and its Human Design gate, stay uncertain without a clock time."
    return (
        '<table class="pl"><tr><th>Planet</th><th>Zodiac sign</th><th class="hs">House</th></tr>'
        f"{rows}</table><p class='small muted' style='margin-top:7px'>{e(note)}</p>"
    )


def _astro_table_page(reading: dict) -> str:
    lead = "Tropical zodiac, Placidus houses. " + reading["when_label"] + "."
    if not reading["time_known"]:
        lead = "Tropical zodiac. Birth time unknown, so there is no rising sign and no houses."
    body = _head("Astrology", "Astrology · your chart", "Your placements at a glance", lead)
    body += _table(reading)
    return _page(body)


def _bars(data: dict, colors: dict) -> str:
    total = sum(data.values()) or 1
    chunks = []
    for key, value in data.items():
        color = colors.get(key, "#B8894A")
        chunks.append(
            f'<div class="small" style="display:flex;justify-content:space-between"><span>{e(key)}</span><span>{value}</span></div>'
            f'<div class="bar"><i style="width:{value / total * 100:.1f}%;background:{color}"></i></div>'
        )
    return "".join(chunks)


def _astro_story_page(reading: dict) -> str:
    chart = reading["chart"]
    positions = chart["positions"]
    body = _head("Astrology", "Astrology · the big three", "Sun, Moon and Rising", "Who you are, what you need, and how you arrive.")
    keys = ["Sun", "Moon", "Rising"] if reading["time_known"] else ["Sun", "Moon"]
    for key in keys:
        item = positions.get(key)
        if key == "Rising" and not reading["time_known"]:
            continue
        sign = item["sign"] if item else ""
        if item and len(item.get("signs") or []) > 1:
            sign = " or ".join(item["signs"])
        house = item["house"] if item else None
        title = f"{key} in {sign}"
        if house:
            title += f" · {ordinal(house)} house"
        elif key != "Rising":
            title += " · house needs birth time"
        text = placement_text(key, item["sign"] if item else sign, house, positions) if item else ""
        if item and len(item.get("signs") or []) > 1:
            text = (
                f"The Moon changes sign on this date, from {item['signs'][0]} to {item['signs'][-1]}. "
                "Both are possible. A birth time is what decides it."
            )
        prefix = "" if key == "Rising" else PLANET_GLYPH[key] + "  "
        body += _card(f"<p style='margin:0'>{e(text)}</p>", f"{prefix}{title}")
    if not reading["time_known"]:
        body += _card(
            "<p style='margin:0'>The ascendant is the sign rising on the eastern horizon, and it changes about every two hours. "
            "Without a birth time there is no honest rising sign and no honest house. Noon is not a substitute.</p>",
            "Rising · needs birth time",
        )
    body += (
        '<div class="row"><div>'
        + _card(_bars(chart["elements"], EL_COLOR), "Elements")
        + "</div><div>"
        + _card(_bars(chart["modalities"], {"Cardinal": "#B8894A", "Fixed": "#A3264F", "Mutable": "#4C7FA8"}), "Modalities")
        + "</div></div>"
    )
    body += _card(f"<p style='margin:0'><b>Dominant themes.</b> {e(in_short(chart))}</p>", "In short", "gold")
    return _page(body)


def _arrow(total: int, reduced: int) -> str:
    if total == reduced:
        return str(total)
    return f"{total}→{reduced}"


def _finish(total: int, result: int) -> str:
    master = " (master number, kept)" if result in (11, 22, 33) else ""
    if total == result:
        return f"{result}{master}"
    return f"{total} → {result}{master}"


def _num_core(reading: dict) -> str:
    num = reading["num"]
    y, m, d = reading["year"], reading["month"], reading["day"]
    mr, dr, yr, total = num["lp_parts"]
    rows = num["words"]
    exp_eq = " + ".join(f"{row['word']} {_arrow(row['t'], part)}" for row, part in zip(rows, num["exp_parts"]))
    exp_sum = " + ".join(str(p) for p in num["exp_parts"])
    exp_line = f"{exp_eq} = {exp_sum} = {_finish(sum(num['exp_parts']), num['expression'])}"
    lp_line = f"Month {m} → {mr}, day {d} → {dr}, year {y} → {yr}. {mr} + {dr} + {yr} = {_finish(total, num['lifepath'])}"
    body = _head(
        "Numerology", "Numerology · core numbers", "Life Path and Expression",
        "Pythagorean numerology. Your numbers come from your full birth name and birth date.",
    )
    body += _card(
        "<div class='row'><div><div class='l' style='font-size:6.6pt;letter-spacing:.16em;color:#8E6430'>LIFE PATH</div>"
        f"<div class='num'>{num['lifepath']}</div></div><div style='flex:3'>"
        f"<p class='eq'>{e(lp_line)}</p><p style='margin:0'>{e(number_text('lifepath', num['lifepath'], num, d))}</p>"
        "</div></div>",
        f"Life Path {num['lifepath']}",
        "gold",
    )
    body += _card(
        "<div class='row'><div><div class='l' style='font-size:6.6pt;letter-spacing:.16em;color:#8E6430'>EXPRESSION</div>"
        f"<div class='num'>{num['expression']}</div></div><div style='flex:3'>"
        f"<p class='eq'>{e(exp_line)}</p><p style='margin:0'>{e(number_text('expression', num['expression'], num, d))}</p>"
        "</div></div>",
        f"Expression {num['expression']}",
    )
    body += _card(
        "<p class='small' style='margin:0'>Method: A to I = 1 to 9, J to R = 1 to 9, S to Z = 1 to 8. "
        "Apostrophes, hyphens, and accents are folded out, then each name is added and reduced before the names are combined. "
        "Master numbers 11, 22, and 33 are kept when they appear. Y is a vowel only when no A, E, I, O, or U sits beside it in the same word.</p>",
        "How it is calculated",
    )
    return _page(body)


def _letters(reading: dict) -> str:
    from .numerology import reduce

    chunks = []
    for row in reading["num"]["words"]:
        cells = "".join(
            f'<td class="{"v" if vowel else ""}">{e(char)}<br><b>{n}</b></td>'
            for char, n, vowel in row["letters"]
        )
        chunks.append(
            f'<div style="margin-bottom:6px"><div class="small"><b>{e(row["word"])}</b> · vowels {row["v"]} · '
            f'consonants {row["c"]} · total {row["t"]} (reduces to {reduce(row["t"])})</div>'
            f'<table class="letters"><tr>{cells}</tr></table></div>'
        )
    return "".join(chunks)


def _num_name(reading: dict) -> str:
    num = reading["num"]
    d = reading["day"]
    soul_eq = " + ".join(str(p) for p in num["su_parts"])
    per_eq = " + ".join(str(p) for p in num["pe_parts"])
    body = _head(
        "Numerology", "Numerology · your name in numbers", "Soul Urge, Personality and Birthday",
        "Shaded letters are vowels, the Soul Urge. Unshaded letters are consonants, the Personality.",
    )
    body += _letters(reading)
    body += '<div class="row"><div>' + _card(
        f"<p class='eq'>Vowels: {e(soul_eq)} = {_finish(sum(num['su_parts']), num['soul'])}</p>"
        f"<p class='small' style='margin:0'>{e(number_text('soul', num['soul'], num, d))}</p>",
        f"Soul Urge {num['soul']}",
    ) + "</div><div>" + _card(
        f"<p class='eq'>Consonants: {e(per_eq)} = {_finish(sum(num['pe_parts']), num['personality'])}</p>"
        f"<p class='small' style='margin:0'>{e(number_text('personality', num['personality'], num, d))}</p>",
        f"Personality {num['personality']}",
    ) + "</div></div>"
    body += _card(
        f"<p class='eq'>{_finish(reading['day'], num['birthday'])}</p>"
        f"<p style='margin:0'>{e(number_text('birthday', num['birthday'], num, d))}</p>",
        f"Birthday {num['birthday']}",
    )
    return _page(body)


def _num_year(reading: dict) -> str:
    num = reading["num"]
    year = num["calendar_year"]
    m1 = reduce_fully(reading["month"])
    d1 = reduce_fully(reading["day"])
    yred = reduce_fully(sum(int(c) for c in str(year)))
    raw = m1 + d1 + yred
    py = num["personal_year"]
    from .numerology import LETTERS
    init_eq = " + ".join(f"{ch} ({LETTERS[ch]})" for ch in num["initials"])
    init_total = sum(LETTERS[ch] for ch in num["initials"])
    body = _head(
        "Numerology", "Numerology · this year", "Your Personal Year",
        "A look at where you are in the nine-year cycle. Personal Year follows the calendar year, January through December.",
    )
    body += _card(
        "<div class='row'><div><div style='font-size:6.6pt;letter-spacing:.16em;color:#8E6430'>PERSONAL YEAR "
        f"{year}</div><div class='num'>{py}</div></div><div style='flex:3'>"
        f"<p class='eq'>Birth month {m1} + birth day {d1} + {year} → {yred} = {_finish(raw, py)}</p>"
        f"<p style='margin:0'>{e(PY_TXT[py])}</p></div></div>",
        f"Personal Year {py}",
        "gold",
    )
    body += _card(f"<p style='margin:0'>{e(debt_text(num['debts']))}</p>", "Karmic debt" if num["debts"] else "Karmic debt numbers")
    body += '<div class="row"><div>' + _card(
        f"<p class='small' style='margin:0'>{e(number_text('attitude', num['attitude'], num, reading['day']))}</p>",
        f"Attitude {num['attitude']}",
    ) + "</div><div>" + _card(
        f"<p class='small' style='margin:0'>{e(number_text('maturity', num['maturity'], num, reading['day']))}</p>",
        f"Maturity {num['maturity']}",
    ) + "</div></div>"
    body += _card(
        f"<p class='eq' style='margin:0 0 4px'>{e(init_eq)} = {_finish(init_total, num['balance'])}</p>"
        f"<p class='small' style='margin:0'>{e(number_text('balance', num['balance'], num, reading['day']))}</p>",
        f"Balance {num['balance']}",
    )
    body += (
        "<div class='card gold'><h4>Mabonx</h4>"
        "<p style='margin:0'>More from Madi Miller lives at <a href='https://mabonx.com'>mabonx.com</a>.</p></div>"
        "<div class='disc'>This report is for reflection and entertainment. It is not a prediction and it is not medical, "
        "psychological, financial, legal, or other professional advice. Astrology, Human Design, and numerology are never "
        "used for hiring or screening, and birth information from this reading is never shared with employers. "
        "Master numbers 11, 22, and 33 are kept for the name and the Life Path. Personal Year is the calendar year and is fully reduced.</div>"
    )
    return _page(body)


def render_html(reading: dict) -> str:
    pages = [
        cover(reading),
        _hd_page(reading),
        _astro_table_page(reading),
        _astro_story_page(reading),
        _num_core(reading),
        _num_name(reading),
        _num_year(reading),
    ]
    return (
        "<!doctype html><html><head><meta charset='utf-8'><style>"
        + _font_css() + CSS
        + "</style></head><body>"
        + "".join(pages)
        + "</body></html>"
    )


def render_pdf(reading: dict) -> bytes:
    html = render_html(reading)
    return HTML(string=html, base_url=str(ROOT)).write_pdf()
