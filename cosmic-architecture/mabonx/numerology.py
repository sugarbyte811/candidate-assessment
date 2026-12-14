"""Pythagorean numerology, matching the Mabonx prototype's rules.

Master numbers 11, 22, and 33 are kept for name numbers and the Life Path,
including when a single name reduces to one of them before the names are
added together. The letter Y is a vowel only when no A, E, I, O, or U sits
beside it in the same word. Personal Year uses the calendar year and is
fully reduced (11 becomes 2), which is how the prototype computes it.
"""

from __future__ import annotations

import unicodedata
from datetime import date

MASTER = (11, 22, 33)
LETTERS = {chr(65 + i): (i % 9) + 1 for i in range(26)}


def reduce(n: int, keep=MASTER) -> int:
    n = abs(int(n))
    while n > 9 and n not in keep:
        n = sum(int(c) for c in str(n))
    return n


def reduce_fully(n: int) -> int:
    n = abs(int(n))
    while n > 9:
        n = sum(int(c) for c in str(n))
    return n


def _fold(text: str) -> str:
    text = unicodedata.normalize("NFKD", text)
    return "".join(c for c in text if not unicodedata.combining(c))


def name_words(full_name: str) -> list[str]:
    folded = _fold(full_name).replace("'", "").replace("’", "").replace("-", "")
    words = []
    for raw in folded.upper().split():
        letters = "".join(c for c in raw if "A" <= c <= "Z")
        if letters:
            words.append(letters)
    return words


def is_vowel(word: str, index: int) -> bool:
    """Y is a vowel when neither neighbor is A, E, I, O, or U."""
    char = word[index]
    if char in "AEIOU":
        return True
    if char == "Y":
        neighbors = [word[j] for j in (index - 1, index + 1) if 0 <= j < len(word)]
        return not any(n in "AEIOU" for n in neighbors)
    return False


def _word_row(word: str) -> dict:
    letters = [(c, LETTERS[c], is_vowel(word, i)) for i, c in enumerate(word)]
    vowels = sum(n for _, n, vowel in letters if vowel)
    consonants = sum(n for _, n, vowel in letters if not vowel)
    return {"word": word, "letters": letters, "v": vowels, "c": consonants, "t": vowels + consonants}


def _first_personal_year_one(year0: int, after: int, py_of) -> int:
    year = year0 + after
    for _ in range(30):
        if py_of(year) == 1:
            return year
        year += 1
    return year


def compute(full_name: str, year: int, month: int, day: int, *, today: date | None = None, py_years=None) -> dict:
    today = today or date.today()
    words = name_words(full_name)
    if not words:
        raise ValueError("name has no letters")
    rows = [_word_row(w) for w in words]

    def parts(key):
        return [reduce(row[key]) for row in rows]

    exp_parts = parts("t")
    su_parts = parts("v")
    pe_parts = parts("c")
    exp_unred = sum(row["t"] for row in rows)
    su_unred = sum(row["v"] for row in rows)
    pe_unred = sum(row["c"] for row in rows)
    expression = reduce(sum(exp_parts))
    soul = reduce(sum(su_parts))
    personality = reduce(sum(pe_parts))

    mr, dr, yr = reduce(month), reduce(day), reduce_fully(year)
    lp_total = mr + dr + yr
    lifepath = reduce(lp_total)
    birthday = reduce(day)
    attitude = reduce(month + day)
    maturity = reduce(lifepath + expression)
    initials = [w[0] for w in words]
    balance = reduce(sum(LETTERS[c] for c in initials))

    digits = {d: 0 for d in range(1, 10)}
    for row in rows:
        for _, n, _ in row["letters"]:
            digits[n] += 1
    peak = max(digits.values()) if digits else 0
    hidden = [k for k, v in digits.items() if v == peak and peak > 0]
    lessons = [k for k, v in digits.items() if v == 0]

    debts = []
    for label, total in (
        ("Life Path", lp_total),
        ("Expression", exp_unred),
        ("Soul Urge", su_unred),
        ("Personality", pe_unred),
        ("Birthday", day),
    ):
        if total in (13, 14, 16, 19):
            debts.append([label, total])

    m1, d1 = reduce_fully(month), reduce_fully(day)
    pinnacle_vals = [reduce_fully(m1 + d1), reduce_fully(d1 + yr)]
    pinnacle_vals.append(reduce_fully(pinnacle_vals[0] + pinnacle_vals[1]))
    pinnacle_vals.append(reduce_fully(m1 + yr))
    first_end = 36 - reduce_fully(lifepath)
    spans = [
        (0, first_end),
        (first_end + 1, first_end + 9),
        (first_end + 10, first_end + 18),
        (first_end + 19, None),
    ]
    pinnacles = [{"n": n, "start": a, "end": b} for n, (a, b) in zip(pinnacle_vals, spans)]
    challenges_n = [abs(m1 - d1), abs(d1 - yr), abs(abs(m1 - d1) - abs(d1 - yr)), abs(m1 - yr)]
    challenges = [{"n": n, "start": a, "end": b} for n, (a, b) in zip(challenges_n, spans)]

    def personal_year(y: int) -> int:
        return reduce_fully(m1 + d1 + reduce_fully(sum(int(c) for c in str(y))))

    py1_a = _first_personal_year_one(year, 27, personal_year)
    py1_b = _first_personal_year_one(year, 54, personal_year)
    periods = [
        {"n": m1, "start": year, "end": py1_a - 1},
        {"n": d1, "start": py1_a, "end": py1_b - 1},
        {"n": yr, "start": py1_b, "end": None},
    ]
    if py_years is None:
        py_years = range(today.year, today.year + 9)
    py = {y: personal_year(y) for y in py_years}
    if today.year not in py:
        py[today.year] = personal_year(today.year)
    personal_month = reduce_fully(py[today.year] + reduce_fully(today.month))
    personal_day = reduce_fully(personal_month + reduce_fully(today.day))

    return {
        "words": rows,
        "expression": expression,
        "soul": soul,
        "personality": personality,
        "exp_parts": exp_parts,
        "su_parts": su_parts,
        "pe_parts": pe_parts,
        "exp_unred": exp_unred,
        "su_unred": su_unred,
        "pe_unred": pe_unred,
        "lp_parts": [mr, dr, yr, lp_total],
        "lifepath": lifepath,
        "birthday": birthday,
        "attitude": attitude,
        "maturity": maturity,
        "initials": initials,
        "balance": balance,
        "digits": digits,
        "hidden": hidden,
        "lessons": lessons,
        "debts": debts,
        "pinnacles": pinnacles,
        "challenges": challenges,
        "periods": periods,
        "py": py,
        "pm": personal_month,
        "pd": personal_day,
        "personal_year": py[today.year],
        "calendar_year": today.year,
    }
