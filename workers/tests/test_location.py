import pytest

from filtering.location import matches_location


@pytest.mark.parametrize("posting_location, requested_location", [
    ("Toronto", "Toronto"),
    ("Toronto, Ontario", "Toronto"),
    ("Toronto, ON, Canada", "Toronto"),
    ("TORONTO", "Toronto"),
    ("toronto", "TORONTO"),
    (" Toronto ", "Toronto"),
    ("Toronto", " Toronto "),
    ("Greater Toronto Area", "Toronto"),
    ("Toronto / Vancouver", "Toronto"),
    ("Toronto - Remote", "Toronto"),
    ("Toronto (Hybrid)", "Toronto"),
    ("New York, USA", "New York"),
    ("San Francisco, California", "San Francisco"),
    ("St. John's, Newfoundland", "St. John's")
])
# Test that matching locations are successfully identified.
def test_matches_location(posting_location, requested_location):
    assert matches_location(posting_location, requested_location)


@pytest.mark.parametrize("posting_location, requested_location", [
    ("Vancouver", "Toronto"),
    ("Gainesville, VA", "Toronto"),
    ("Mississauga, Ontario", "Toronto"),
    ("Yorkshire", "York"),
    ("Toronto123", "Toronto"),
    ("MyToronto", "Toronto"),
    ("Remote", "Toronto"),
    ("StX John's", "St. John's"),
    ("", "Toronto"),
    ("   ", "Toronto"),
    (None, "Toronto")
])
# Test that unrelated or missing locations do not match.
def test_non_matching_location(posting_location, requested_location):
    assert not matches_location(posting_location, requested_location)


@pytest.mark.parametrize("requested_location", [
    "",
    " ",
    "\t",
    "\n"
])
# Test that empty requested locations raise appropriate errors.
def test_invalid_requested_location(requested_location):
    with pytest.raises(ValueError):
        matches_location("Toronto", requested_location)


# Test that an invalid requested location raises an error even when the posting location is missing.
def test_invalid_requested_location_missing_posting():
    with pytest.raises(ValueError):
        matches_location(None, "")