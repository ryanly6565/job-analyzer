import httpx
import pytest

from collection.greenhouse import (
    extract_job_identifiers,
    fetch_job_info,
    parse_job_data
)
from collection.utils import clean_description

from models.job_posting import JobPosting


@pytest.fixture(autouse=True)
# Fixture for stopping HTTP requests from happening, and failing on an unintended execution.
def prevent_http_requests(monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("Unexpected HTTP request.")

    monkeypatch.setattr(
        "collection.greenhouse.httpx.get",
        unexpected_request
    )


@pytest.mark.parametrize("url", [
    "https://job-boards.greenhouse.io/doordash/jobs/12345",
    "https://boards.greenhouse.io/doordash/jobs/12345",
    "https://boards.greenhouse.io/doordash/jobs/12345/",
    "https://boards.greenhouse.io/doordash/jobs/12345?source=test",
    "https://boards.greenhouse.io/doordash/jobs/12345#description",
])
# Test that identifiers can be extracted properly.
def test_extract_valid_identifiers(url):
    assert extract_job_identifiers(url) == ("doordash", "12345")


@pytest.mark.parametrize("url", [
    "",
    "not-a-url",
    "https://example.com/doordash/jobs/12345",
    "https://boards.greenhouse.io.example.com/doordash/jobs/12345",
    "http://boards.greenhouse.io/doordash/jobs/12345",
    "https://boards.greenhouse.io/doordash",
    "https://boards.greenhouse.io/doordash/jobs",
    "https://boards.greenhouse.io/doordash/jobs/abc",
    "https://boards.greenhouse.io/doordash/jobs/１２３",
    "https://boards.greenhouse.io/doordash/postings/12345",
    "https://boards.greenhouse.io/doordash/jobs/12345/extra",
    "https://boards.greenhouse.io/../jobs/12345",
])
# Test that malformed paths raise appropriate errors.
def test_extract_invalid_identifiers(url):
    with pytest.raises(ValueError):
        extract_job_identifiers(url)


@pytest.mark.parametrize("content, expected", [
    ("", ""),
    ("Plain text", "Plain text"),
    ("<p>Hello</p>", "Hello"),
    ("&lt;p&gt;Hello&lt;/p&gt;", "Hello"),
    ("<p>Hello</p><p>World</p>", "Hello World"),
    ("<p>  Hello  </p>", "Hello"),
    ("<ul><li>Python</li><li>Java</li></ul>", "Python Java"),
])
# Test that cleaning descriptions returns appropriate results.
def test_clean_description(content, expected):
    assert clean_description(content) == expected


@pytest.fixture
# Fixture for job data
def job_data():
    return {
        "id": 12345,
        "title": "Software Developer",
        "company_name": "Example Company",
        "location": {
            "name": "Toronto, ON"
        },
        "content": "&lt;p&gt;Experience with Python&lt;/p&gt;",
        "absolute_url": (
            "https://boards.greenhouse.io/example/jobs/12345"
        ),
        "first_published": "2026-12-01T00:00:00Z",
        "updated_at": "2026-12-10T00:00:00Z"
    }


# Test that parsing job data returns expected results.
def test_parse_job_data(job_data):
    result = parse_job_data(job_data)

    expected = JobPosting(
        "12345",
        "greenhouse",
        "Software Developer",
        "Example Company",
        "Toronto, ON",
        "Experience with Python",
        "https://boards.greenhouse.io/example/jobs/12345",
        "2026-12-01T00:00:00Z",
        "2026-12-10T00:00:00Z"
    )

    assert result == expected


# Test that parsing accepts missing optional fields.
def test_parse_missing_optional_fields(job_data):
    del job_data["location"]
    del job_data["first_published"]
    del job_data["updated_at"]

    expected = JobPosting(
        "12345",
        "greenhouse",
        "Software Developer",
        "Example Company",
        None,
        "Experience with Python",
        "https://boards.greenhouse.io/example/jobs/12345",
        None,
        None
    )

    assert parse_job_data(job_data) == expected


@pytest.mark.parametrize("field", [
    "id",
    "title",
    "company_name",
    "content",
    "absolute_url"
])
# Test that parsing errors on missing required fields.
def test_parse_missing_required_field(job_data, field):
    del job_data[field]

    with pytest.raises(KeyError):
        parse_job_data(job_data)


# Test that fetch job info retrieves the correct result.
def test_fetch_job_info(monkeypatch, job_data):
    def mock_get(url, timeout):
        assert url == (
            "https://boards-api.greenhouse.io/v1/boards/example/jobs/12345"
        )
        assert timeout == 30

        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json=job_data
        )

    monkeypatch.setattr(
        "collection.greenhouse.httpx.get",
        mock_get
    )

    result = fetch_job_info(
        "https://boards.greenhouse.io/example/jobs/12345"
    )

    assert result == job_data


@pytest.mark.parametrize("status_code", [404, 429, 500])
# Test that if fetching the html returns an error code it is successfully propagated.
def test_fetch_http_error(monkeypatch, status_code):
    def mock_get(url, **kwargs):
        return httpx.Response(
            status_code,
            request=httpx.Request("GET", url)
        )

    monkeypatch.setattr(
        "collection.greenhouse.httpx.get",
        mock_get
    )

    with pytest.raises(httpx.HTTPStatusError):
        fetch_job_info(
            "https://boards.greenhouse.io/example/jobs/12345"
        )


@pytest.mark.parametrize("exception", [
    httpx.ConnectError,
    httpx.ReadTimeout
])
# Test that fetching html content raise appropriate errors on network failure.
def test_fetch_network_failure(monkeypatch, exception):
    def mock_get(*args, **kwargs):
        raise exception("Simulated network failure")

    monkeypatch.setattr(
        "collection.greenhouse.httpx.get",
        mock_get
    )

    with pytest.raises(exception):
        fetch_job_info(
            "https://boards.greenhouse.io/example/jobs/12345"
        )