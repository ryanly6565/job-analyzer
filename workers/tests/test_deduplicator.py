import pytest

from collection.deduplication import deduplicate_postings
from models.job_posting import JobPosting


@pytest.fixture
# Fixture for job postings
def postings():
    return [
        JobPosting(
            "12345",
            "greenhouse",
            "Software Developer",
            "Example Company",
            "Toronto, Ontario",
            "Experience with Python",
            "https://boards.greenhouse.io/example/jobs/12345",
            None,
            None
        ),
        JobPosting(
            "67890",
            "greenhouse",
            "Backend Developer",
            "Example Company",
            "Toronto, Ontario",
            "Experience with Java",
            "https://boards.greenhouse.io/example/jobs/67890",
            None,
            None
        ),
        JobPosting(
            "12345",
            "lever",
            "Software Engineer",
            "Another Company",
            "Toronto, Ontario",
            "Experience with SQL",
            "https://jobs.lever.co/example/12345",
            None,
            None
        )
    ]


# Test that deduplication works for an empty list.
def test_deduplicate_empty_postings():
    assert deduplicate_postings([]) == []


# Test that a single job posting is preserved.
def test_deduplicate_single_posting(postings):
    assert deduplicate_postings([postings[0]]) == [postings[0]]


# Test that unique job postings are preserved.
def test_deduplicate_unique_postings(postings):
    assert deduplicate_postings(postings) == postings


# Test that duplicate postings from the same provider are removed.
def test_deduplicate_duplicate_postings(postings):
    data = [postings[0], postings[0], postings[1], postings[1]]

    assert deduplicate_postings(data) == [
        postings[0],
        postings[1]
    ]


# Test that postings with the same external ID from different providers are preserved.
def test_deduplicate_different_providers(postings):
    data = [postings[0], postings[2]]

    assert deduplicate_postings(data) == data


# Test that postings with different external IDs from the same provider are preserved.
def test_deduplicate_different_ids(postings):
    data = [postings[0], postings[1]]

    assert deduplicate_postings(data) == data


# Test that deduplication preserves the original ordering.
def test_deduplicate_preserves_order(postings):
    data = [
        postings[2],
        postings[0],
        postings[2],
        postings[1],
        postings[0]
    ]

    assert deduplicate_postings(data) == [
        postings[2],
        postings[0],
        postings[1]
    ]


# Test that deduplication preserves the first occurrence of a posting
def test_deduplicate_preserves_first_occurrence(postings):
    duplicate = JobPosting(
        "12345",
        "greenhouse",
        "Updated Software Developer",
        "Example Company",
        "Toronto, Ontario",
        "Experience with Python and SQL",
        "https://boards.greenhouse.io/example/jobs/12345?source=Indeed",
        None,
        None
    )

    result = deduplicate_postings([postings[0], duplicate])

    assert result == [postings[0]]
    assert result[0] is postings[0]


# Test that deduplication does not modify the original list.
def test_deduplicate_does_not_modify_input(postings):
    data = [postings[0], postings[0], postings[1]]
    original = data.copy()

    deduplicate_postings(data)

    assert data == original


# Test that deduplication returns a new list.
def test_deduplicate_returns_new_list(postings):
    result = deduplicate_postings(postings)

    assert result == postings
    assert result is not postings