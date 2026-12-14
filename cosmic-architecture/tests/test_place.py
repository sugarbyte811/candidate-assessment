"""Coordinates posted from the place list skip geocoding when they are valid."""

from mabonx.geocode import place_from_selection


def test_valid_selection_is_used_as_is():
    place = place_from_selection(
        "Austin", "Texas", "United States", "30.2672", "-97.7431", "America/Chicago",
    )
    assert place["lat"] == 30.2672
    assert place["lon"] == -97.7431
    assert place["tz"] == "America/Chicago"
    assert place["label"] == "Austin, Texas, United States"


def test_boundary_coordinates_are_accepted():
    south = place_from_selection("South", "", "Place", "-90", "-180", "Etc/UTC")
    north = place_from_selection("North", "", "Place", "90", "180", "Etc/UTC")
    assert south["lat"] == -90 and south["lon"] == -180
    assert north["lat"] == 90 and north["lon"] == 180


def test_missing_or_invalid_selection_falls_back():
    assert place_from_selection("Austin", "Texas", "United States", "", "", "") is None
    assert place_from_selection("Austin", "Texas", "United States", "30", "-97", "") is None
    assert place_from_selection("Austin", "Texas", "United States", "91", "0", "Etc/UTC") is None
    assert place_from_selection("Austin", "Texas", "United States", "0", "181", "Etc/UTC") is None
    assert place_from_selection("Austin", "Texas", "United States", "nope", "0", "Etc/UTC") is None
    assert place_from_selection("Austin", "Texas", "United States", "30", "-97", "Not/A_Real_Zone") is None
