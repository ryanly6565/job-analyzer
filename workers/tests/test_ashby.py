import httpx
import pytest

from collection.ashby import (
    extract_job_identifiers,
    fetch_job_info,
    parse_job_data
)
from collection.ashby import AshbyCollector
from models.job_posting import JobPosting

JOB_ID = "197ab2bf-2079-4487-aacb-9ebca2848318"
JOB_URL = f"https://jobs.ashbyhq.com/cerebras/{JOB_ID}"

OTHER_JOB_ID = "a7794e41-5064-491b-a753-a336ca4fc426"
OTHER_JOB_URL = f"https://jobs.ashbyhq.com/cerebras/{OTHER_JOB_ID}"


@pytest.fixture(autouse=True)
# Fixture for stopping HTTP requests from happening, and failing on an unintended execution.
def prevent_http_requests(monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("Unexpected HTTP request.")

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        unexpected_request
    )


@pytest.mark.parametrize("url", [
    JOB_URL,
    JOB_URL + "/",
    JOB_URL + "/application",
    JOB_URL + "/application/",
    JOB_URL + "?embed=true",
    JOB_URL + "#description",
])
# Test that identifiers can be extracted properly.
def test_extract_valid_identifiers(url):
    assert extract_job_identifiers(url) == ("cerebras", JOB_ID)


@pytest.mark.parametrize("url", [
    "",
    "not-a-url",
    f"http://jobs.ashbyhq.com/cerebras/{JOB_ID}",
    f"https://example.com/cerebras/{JOB_ID}",
    f"https://jobs.ashbyhq.com.example.com/cerebras/{JOB_ID}",
    "https://jobs.ashbyhq.com/cerebras",
    "https://jobs.ashbyhq.com/cerebras/12345",
    f"https://jobs.ashbyhq.com/../{JOB_ID}",
    f"https://jobs.ashbyhq.com/cerebras/{JOB_ID}/unknown",
    f"{JOB_URL}/application/extra",
    f"https://jobs.ashbyhq.com/cerebras/{JOB_ID.replace('-', '')}",
    JOB_URL + OTHER_JOB_ID,
])
# Test that malformed paths raise appropriate errors.
def test_extract_invalid_identifiers(url):
    with pytest.raises(ValueError):
        extract_job_identifiers(url)


@pytest.fixture
# Fixture for job data
def job_data():
    return {
        "title": "Software Developer",
        "location": "Toronto, Ontario",
        "descriptionPlain": "Experience with Python and SQL",
        "jobUrl": JOB_URL,
        "publishedAt": "2026-12-01T00:00:00Z",
        "isListed": True
    }


# Test that parsing job data returns expected results.
def test_parse_job_data(job_data):
    result = parse_job_data(job_data)

    expected = JobPosting(
        JOB_ID,
        "ashby",
        "Software Developer",
        "cerebras",
        "Toronto, Ontario",
        "Experience with Python and SQL",
        JOB_URL,
        "2026-12-01T00:00:00Z",
        None
    )

    assert result == expected


# Test that parsing accepts missing optional fields.
def test_parse_missing_optional_fields(job_data):
    del job_data["location"]
    del job_data["publishedAt"]

    expected = JobPosting(
        JOB_ID,
        "ashby",
        "Software Developer",
        "cerebras",
        None,
        "Experience with Python and SQL",
        JOB_URL,
        None,
        None
    )

    assert parse_job_data(job_data) == expected


# Test that if the json is missing a location it can still be parsed
def test_parse_missing_location(job_data):
    del job_data["location"]

    assert parse_job_data(job_data).location is None


@pytest.mark.parametrize("field", [
    "title",
    "descriptionPlain",
    "jobUrl"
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
            "https://api.ashbyhq.com/posting-api/job-board/cerebras"
        )
        assert timeout == 30

        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"jobs": [job_data]}
        )

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    assert fetch_job_info(JOB_URL) == job_data


# Test that fetching job info retrieves the correct job when the board contains multiple jobs.
def test_fetch_correct_job_from_multiple(monkeypatch, job_data):
    other_job = {
        **job_data,
        "title": "Different Job",
        "jobUrl": OTHER_JOB_URL
    }

    def mock_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"jobs": [other_job, job_data]}
        )

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    assert fetch_job_info(JOB_URL) == job_data


# Test that fetching job info raises an error when the job is missing from the board.
def test_fetch_missing_job(monkeypatch, job_data):
    job_data["jobUrl"] = OTHER_JOB_URL

    def mock_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"jobs": [job_data]}
        )

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    with pytest.raises(ValueError):
        fetch_job_info(JOB_URL)


# Test that fetching job info raises an error when the board contains no jobs.
def test_fetch_empty_board(monkeypatch):
    def mock_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"jobs": []}
        )

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    with pytest.raises(ValueError):
        fetch_job_info(JOB_URL)


# Test that fetching job info ignores unlisted jobs.
def test_fetch_unlisted_job(monkeypatch, job_data):
    job_data["isListed"] = False

    def mock_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"jobs": [job_data]}
        )

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    with pytest.raises(ValueError):
        fetch_job_info(JOB_URL)


# Test that fetching job info works with additional URL components.
def test_fetch_normalized_url(monkeypatch, job_data):
    def mock_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"jobs": [job_data]}
        )

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    assert fetch_job_info(
        JOB_URL + "/application?embed=true"
    ) == job_data


@pytest.mark.parametrize("status_code", [404, 429, 500])
# Test that if fetching the json returns an error code it is successfully propagated.
def test_fetch_http_error(monkeypatch, status_code):
    def mock_get(url, **kwargs):
        return httpx.Response(
            status_code,
            request=httpx.Request("GET", url)
        )

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    with pytest.raises(httpx.HTTPStatusError):
        fetch_job_info(
            JOB_URL
        )


@pytest.mark.parametrize("exception", [
    httpx.ConnectError,
    httpx.ReadTimeout
])
# Test that fetching json content raises appropriate errors on network failure.
def test_fetch_network_failure(monkeypatch, exception):
    def mock_get(*args, **kwargs):
        raise exception("Simulated network failure")

    monkeypatch.setattr(
        "collection.ashby.httpx.get",
        mock_get
    )

    with pytest.raises(exception):
        fetch_job_info(
            JOB_URL
        )


# Test that the supports function successfully identifies supported Ashby urls
def test_collector_supports():
    collector = AshbyCollector()

    assert collector.supports(JOB_URL)
    assert not collector.supports("https://example.com")


# Test that the collector can successfully retrieve Ashby data
def test_collector_collect(monkeypatch, job_data):
    def mock_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json={"jobs": [job_data]}
        )

    monkeypatch.setattr("collection.ashby.httpx.get", mock_get)

    collector = AshbyCollector()

    assert collector.collect(JOB_URL) == parse_job_data(job_data)