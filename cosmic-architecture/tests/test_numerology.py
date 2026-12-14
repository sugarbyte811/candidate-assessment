"""Pythagorean rules: masters kept, the Y vowel rule, calendar-year Personal Year."""

from datetime import date

from mabonx.numerology import compute, is_vowel, reduce, reduce_fully


def test_master_numbers_are_kept():
    assert reduce(11) == 11
    assert reduce(22) == 22
    assert reduce(33) == 33
    assert reduce(29) == 11
    assert reduce(38) == 11
    assert reduce(44) == 8
    assert reduce_fully(11) == 2
    assert compute("A" * 11, 1990, 1, 1)["expression"] == 11
    assert compute("A" * 22, 1990, 1, 1)["expression"] == 22
    assert compute("A" * 33, 1990, 1, 1)["expression"] == 33
    two_elevens = compute("A" * 11 + " " + "A" * 11, 1990, 1, 1)
    assert two_elevens["exp_parts"] == [11, 11]
    assert two_elevens["expression"] == 22


def test_life_path_keeps_masters_and_karmic_totals():
    eleven = compute("Ann Example", 1998, 11, 18)
    assert eleven["lp_parts"][:3] == [11, 9, 9]
    assert eleven["lifepath"] == 11
    twenty_two = compute("Ann Example", 2016, 11, 2)
    assert twenty_two["lifepath"] == 22
    thirty_three = compute("Ann Example", 1998, 2, 22)
    assert thirty_three["lp_parts"][0] == 2
    assert thirty_three["lp_parts"][1] == 22
    assert thirty_three["lifepath"] == 33
    assert thirty_three["birthday"] == 22


def test_y_is_a_vowel_only_without_a_neighboring_vowel():
    assert is_vowel("LYNN", 1) is True
    assert is_vowel("MARY", 3) is True
    assert is_vowel("YOUNG", 0) is False
    assert is_vowel("MAY", 2) is False
    lynn = compute("Lynn Example", 1990, 1, 1)
    mary = compute("Mary Example", 1990, 1, 1)
    young = compute("Young Example", 1990, 1, 1)
    assert lynn["words"][0]["v"] == 7
    assert mary["words"][0]["v"] == 8
    assert young["words"][0]["v"] == 9
    assert young["words"][0]["c"] == 19


def test_personal_year_is_calendar_year_and_fully_reduced():
    # 1 + 1 + (2+0+1+6 = 9) = 11, which Personal Year reduces to 2.
    born = compute("Ann Example", 1990, 1, 1, today=date(2016, 1, 1), py_years=[2016])
    assert 1 + 1 + 9 == 11
    assert born["personal_year"] == 2
    assert born["py"][2016] == 2
    # The same calendar year is used in January and December. It does not restart on the birthday.
    january = compute("Jane Marie Example", 1990, 6, 15, today=date(2026, 1, 1), py_years=[2026])
    december = compute("Jane Marie Example", 1990, 6, 15, today=date(2026, 12, 31), py_years=[2026])
    assert january["personal_year"] == december["personal_year"] == 4
    assert january["pm"] != december["pm"]
