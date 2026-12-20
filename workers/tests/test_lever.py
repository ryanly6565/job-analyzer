import httpx
import pytest

from collection.lever import (
    extract_job_identifiers,
    fetch_job_info,
    parse_job_data,
    extract_description
)
from collection.lever import LeverCollector
from models.job_posting import JobPosting

JOB_ID = "be8c4d4c-98f0-420c-a9aa-cfac05f4e8b7"
JOB_URL = f"https://jobs.lever.co/shyftlabs/{JOB_ID}"


@pytest.fixture(autouse=True)
# Fixture for stopping HTTP requests from happening, and failing on an unintended execution.
def prevent_http_requests(monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("Unexpected HTTP request.")

    monkeypatch.setattr(
        "collection.lever.httpx.get",
        unexpected_request
    )


@pytest.mark.parametrize("url", [
    JOB_URL,
    JOB_URL + "/",
    JOB_URL + "/apply",
    JOB_URL + "/apply/",
    JOB_URL + "?source=Indeed",
    JOB_URL + "#description",
])
# Test that identifiers can be extracted properly.
def test_extract_valid_identifiers(url):
    assert extract_job_identifiers(url) == ("shyftlabs", JOB_ID)


@pytest.mark.parametrize("url", [
    "",
    "not-a-url",
    f"http://jobs.lever.co/shyftlabs/{JOB_ID}",
    f"https://example.com/shyftlabs/{JOB_ID}",
    f"https://jobs.lever.co.example.com/shyftlabs/{JOB_ID}",
    "https://jobs.lever.co/shyftlabs",
    "https://jobs.lever.co/shyftlabs/12345",
    f"https://jobs.lever.co/../{JOB_ID}",
    f"https://jobs.lever.co/shyftlabs/{JOB_ID}/unknown",
    f"{JOB_URL}/apply/extra",
    f"https://jobs.lever.co/shyftlabs/{JOB_ID.replace('-', '')}",
])
# Test that malformed paths raise appropriate errors.
def test_extract_invalid_identifiers(url):
    with pytest.raises(ValueError):
        extract_job_identifiers(url)


@pytest.fixture
# Fixture for job data
def job_data():
    return {
        "id": JOB_ID,
        "text": "Software Developer",
        "hostedUrl": JOB_URL,
        "categories": {
            "location": "Toronto, Ontario"
        },
        "descriptionPlain": "About the role",
        "lists": [
            {
                "text": "Requirements",
                "content": "<li>Python</li><li>SQL</li>"
            }
        ],
        "additionalPlain": "About the company"
    }


# Test that extracting description from Lever's format works
def test_extract_description(job_data):
    expected = (
        "About the role\n"
        "Requirements\n"
        "Python SQL\n"
        "About the company"
    )

    assert extract_description(job_data) == expected


# Test that extracting descriptions ignores empty lists
def test_extract_description_empty_lists():
    data = {
        "descriptionPlain": "About the role",
        "lists": [],
        "additionalPlain": "About the company"
    }

    assert extract_description(data) == (
        "About the role\nAbout the company"
    )


# Test that extracting descriptions works when optional fields are missing
def test_extract_description_missing_optional_fields():
    assert extract_description({
        "descriptionPlain": "About the role"
    }) == "About the role"


# Test that extracting descriptions works when description is empty
def test_extract_empty_description():
    assert extract_description({}) == ""


# Test that extracting descriptions works for cleaning multiple elements in the list
def test_extract_multiple_sections():
    data = {
        "lists": [
            {
                "text": "Requirements",
                "content": "<li>Python</li>"
            },
            {
                "text": "Responsibilities",
                "content": "<li>Develop APIs</li>"
            }
        ]
    }

    assert extract_description(data) == (
        "Requirements\nPython\nResponsibilities\nDevelop APIs"
    )


# Test that parsing job data returns expected results.
def test_parse_job_data(job_data):
    result = parse_job_data(job_data)

    expected = JobPosting(
        JOB_ID,
        "lever",
        "Software Developer",
        "shyftlabs",
        "Toronto, Ontario",
        "About the role\nRequirements\nPython SQL\nAbout the company",
        JOB_URL,
        None,
        None
    )

    assert result == expected


# Test that parsing accepts missing optional fields.
def test_parse_missing_optional_fields(job_data):
    del job_data["categories"]
    del job_data["lists"]
    del job_data["additionalPlain"]

    expected = JobPosting(
        JOB_ID,
        "lever",
        "Software Developer",
        "shyftlabs",
        None,
        "About the role",
        JOB_URL,
        None,
        None
    )

    assert parse_job_data(job_data) == expected


# Test that if the json is missing a location it can still be parsed
def test_parse_missing_location(job_data):
    del job_data["categories"]

    assert parse_job_data(job_data).location is None


@pytest.mark.parametrize("field", [
    "id",
    "text",
    "hostedUrl"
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
            f"https://api.lever.co/v0/postings/shyftlabs/{JOB_ID}"
        )
        assert timeout == 30

        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json=job_data
        )

    monkeypatch.setattr(
        "collection.lever.httpx.get",
        mock_get
    )

    assert fetch_job_info(JOB_URL) == job_data


@pytest.mark.parametrize("status_code", [404, 429, 500])
# Test that if fetching the html returns an error code it is successfully propagated.
def test_fetch_http_error(monkeypatch, status_code):
    def mock_get(url, **kwargs):
        return httpx.Response(
            status_code,
            request=httpx.Request("GET", url)
        )

    monkeypatch.setattr(
        "collection.lever.httpx.get",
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
# Test that fetching html content raise appropriate errors on network failure.
def test_fetch_network_failure(monkeypatch, exception):
    def mock_get(*args, **kwargs):
        raise exception("Simulated network failure")

    monkeypatch.setattr(
        "collection.lever.httpx.get",
        mock_get
    )

    with pytest.raises(exception):
        fetch_job_info(
            JOB_URL
        )


# Test that the supports function successfully identifies lever domains
def test_collector_supports():
    collector = LeverCollector()

    assert collector.supports(JOB_URL)
    assert not collector.supports("https://example.com")


# Test that the collector can successfully retrieve Lever data
def test_collector_collect(monkeypatch, job_data):
    def mock_get(url, **kwargs):
        return httpx.Response(
            200,
            request=httpx.Request("GET", url),
            json=job_data
        )

    monkeypatch.setattr("collection.lever.httpx.get", mock_get)

    collector = LeverCollector()

    assert collector.collect(JOB_URL) == parse_job_data(job_data)