import pytest

from filtering.postings import filter_postings
from models.job_posting import JobPosting


@pytest.fixture
# Fixture for job postings with varying locations and seniority levels.
def postings():
    data = [
        ("Junior Software Developer", "Toronto"),
        ("Senior Software Engineer", "Toronto"),
        ("Junior Software Engineer", "Vancouver"),
        ("Software Developer", "Toronto, Ontario"),
        ("Junior Backend Developer", None)
    ]

    return [
        JobPosting(
            str(i),
            "greenhouse",
            title,
            "Example Company",
            location,
            "Experience with Python",
            f"https://boards.greenhouse.io/example/jobs/{i}",
            None,
            None
        )
        for i, (title, location) in enumerate(data, start=1)
    ]


# Test that filtering an empty list returns an empty list.
def test_filter_empty_postings():
    assert filter_postings([], "Toronto", "junior") == []


# Test that postings must satisfy both location and seniority requirements.
def test_filter_location_and_seniority(postings):
    assert filter_postings(postings, "Toronto", "junior") == [
        postings[0],
        postings[3]
    ]


# Test that omitting seniority only filters postings by location.
def test_filter_location_only(postings):
    assert filter_postings(postings, "Toronto") == [
        postings[0],
        postings[1],
        postings[3]
    ]


# Test that unknown locations are excluded.
def test_filter_missing_location(postings):
    assert filter_postings([postings[4]], "Toronto", "junior") == []


# Test that incompatible seniority levels are excluded.
def test_filter_incompatible_seniority(postings):
    assert filter_postings([postings[1]], "Toronto", "junior") == []


# Test that incompatible locations are excluded.
def test_filter_incompatible_location(postings):
    assert filter_postings([postings[2]], "Toronto", "junior") == []


# Test that filtering preserves the original ordering of accepted postings.
def test_filter_preserves_order(postings):
    data = [
        postings[3],
        postings[1],
        postings[0]
    ]

    assert filter_postings(data, "Toronto", "junior") == [
        postings[3],
        postings[0]
    ]


# Test that filtering does not modify the original list.
def test_filter_does_not_modify_input(postings):
    original = postings.copy()

    filter_postings(postings, "Toronto", "junior")

    assert postings == original


# Test that filtering returns a new list.
def test_filter_returns_new_list(postings):
    data = [postings[0], postings[3]]

    result = filter_postings(data, "Toronto", "junior")

    assert result == data
    assert result is not data