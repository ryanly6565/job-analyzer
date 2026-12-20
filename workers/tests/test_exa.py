import pytest
import httpx
from discovery.exa import ExaSearchProvider
from models.search_result import SearchResult

provider = ExaSearchProvider("test-api-key")
search = provider.search

# Use mock API requests to avoid credit usage.
@pytest.fixture(autouse=True)
def prevent_http_requests(monkeypatch):
    """Prevent validation tests from consuming API credits."""
    def unexpected_request(*args, **kwargs):
        pytest.fail("Invalid input triggered an HTTP request.")

    monkeypatch.setattr("discovery.exa.httpx.post", unexpected_request)


# Test invalid keywords
@pytest.mark.parametrize("keywords", ["", "   ", "\t"])
def test_invalid_keywords(keywords):
    with pytest.raises(ValueError):
        search(keywords, "Toronto")


# Test invalid locations
@pytest.mark.parametrize("location", ["", "   ", "\t"])
def test_invalid_location(location):
    with pytest.raises(ValueError):
        search("Software developer", location)


# Test invalid limits
@pytest.mark.parametrize("limit", [0, -1, 11, 5.5, True, False])
def test_invalid_limit(limit):
    with pytest.raises(ValueError):
        search("Software developer", "Toronto", limit=limit)

# Test a successful post
def test_successful_search(monkeypatch):
    # Mock post to simulate successful API calls
    def mock_post(*args, **kwargs):
        return httpx.Response(200,
            request=httpx.Request("POST", args[0]),
            json={
                "results": [
                    {
                        "title": "Software Developer",
                        "url": "https://example.com/job/1",
                        "publishedDate": "2026-12-01T00:00:00Z"
                    },
                    {
                        "title": "Backend Developer",
                        "url": "https://example.com/job/2"
                    }
                ]
            }
        )

    monkeypatch.setattr("discovery.exa.httpx.post", mock_post)

    results = search("Software developer", "Toronto")

    assert results == [
        SearchResult(
            "Software Developer",
            "https://example.com/job/1",
            "exa",
            "2026-12-01T00:00:00Z"
        ),
        SearchResult(
            "Backend Developer",
            "https://example.com/job/2",
            "exa",
            None
        )
    ]


# Test when post returns error code
@pytest.mark.parametrize("status_code", [400, 401, 403, 429, 500])
def test_http_error(monkeypatch, status_code):
    # Mock post to simulate failed calls
    def mock_post(*args, **kwargs):
        return httpx.Response(
            status_code,
            request=httpx.Request("POST", args[0])
        )

    monkeypatch.setattr("discovery.exa.httpx.post", mock_post)

    with pytest.raises(httpx.HTTPStatusError):
        search("Software developer", "Toronto")


# Test when a connection failure occurs
@pytest.mark.parametrize("exception",[httpx.ConnectError, httpx.ReadTimeout])
def test_network_failure(monkeypatch, exception):
    # Mock post to simulate connection failures
    def mock_post(*args, **kwargs):
        raise exception("Simulated network failure")

    monkeypatch.setattr("discovery.exa.httpx.post", mock_post)

    with pytest.raises(exception):
        search("Software developer", "Toronto")


# Test that constructed search results have correct parameters
def test_request_parameters(monkeypatch):
    def mock_post(url, headers, json, timeout):
        assert url == "https://api.exa.ai/search"
        assert headers["x-api-key"]
        assert json["query"] == (
            "Junior Software Developer openings in Toronto "
            "with job descriptions"
        )
        assert json["numResults"] == 5
        assert json["type"] == "lite"
        assert timeout == 30

        return httpx.Response(
            200,
            request=httpx.Request("POST", url),
            json={"results": []}
        )

    monkeypatch.setattr("discovery.exa.httpx.post", mock_post)

    search("Software Developer", "Toronto", "Junior", 5)







