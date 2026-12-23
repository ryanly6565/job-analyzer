import httpx
import pytest
from unittest.mock import Mock

from collection.base import JobCollector
from collection.orchestrator import CollectionOrchestrator
from models.job_posting import JobPosting
from models.collection_result import CollectionFailure, CollectionResult

GREENHOUSE_URL = "https://boards.greenhouse.io/example/jobs/12345"
LEVER_URL = "https://jobs.lever.co/example/be8c4d4c-98f0-420c-a9aa-cfac05f4e8b7"
ASHBY_URL = "https://jobs.ashbyhq.com/example/197ab2bf-2079-4487-aacb-9ebca2848318"
UNSUPPORTED_URL = "https://example.com/jobs/12345"

from threading import Barrier, Event, Lock
from time import sleep
from dataclasses import replace

import pytest


@pytest.fixture(autouse=True)
# Fixture for stopping HTTP requests from happening, and failing on an unintended execution.
def prevent_http_requests(monkeypatch):
    def unexpected_request(*args, **kwargs):
        pytest.fail("Unexpected HTTP request.")

    monkeypatch.setattr("httpx.get", unexpected_request)
    monkeypatch.setattr("httpx.post", unexpected_request)


@pytest.fixture
# Fixture for a Greenhouse job posting
def greenhouse_posting():
    return JobPosting(
        "12345",
        "greenhouse",
        "Software Developer",
        "Example Company",
        "Toronto, Ontario",
        "Experience with Python",
        GREENHOUSE_URL,
        None,
        None
    )


@pytest.fixture
# Fixture for a Lever job posting
def lever_posting():
    return JobPosting(
        "be8c4d4c-98f0-420c-a9aa-cfac05f4e8b7",
        "lever",
        "Backend Developer",
        "Example Company",
        "Toronto, Ontario",
        "Experience with Java",
        LEVER_URL,
        None,
        None
    )


@pytest.fixture
# Fixture for an Ashby job posting
def ashby_posting():
    return JobPosting(
        "197ab2bf-2079-4487-aacb-9ebca2848318",
        "ashby",
        "Full Stack Developer",
        "Example Company",
        "Toronto, Ontario",
        "Experience with JavaScript",
        ASHBY_URL,
        None,
        None
    )


@pytest.fixture
# Fixture for a mocked Greenhouse collector
def greenhouse_collector(greenhouse_posting):
    collector = Mock(spec=JobCollector)
    collector.supports.side_effect = lambda url: url == GREENHOUSE_URL
    collector.collect.return_value = greenhouse_posting

    return collector


@pytest.fixture
# Fixture for a mocked Lever collector
def lever_collector(lever_posting):
    collector = Mock(spec=JobCollector)
    collector.supports.side_effect = lambda url: url == LEVER_URL
    collector.collect.return_value = lever_posting

    return collector


@pytest.fixture
# Fixture for a mocked Ashby collector
def ashby_collector(ashby_posting):
    collector = Mock(spec=JobCollector)
    collector.supports.side_effect = lambda url: url == ASHBY_URL
    collector.collect.return_value = ashby_posting

    return collector


@pytest.fixture
# Fixture for the collection orchestrator
def orchestrator(greenhouse_collector, lever_collector, ashby_collector):
    return CollectionOrchestrator([
        greenhouse_collector,
        lever_collector,
        ashby_collector
    ])


# Test that the correct collector can be found for supported urls.
def test_find_collector(
    orchestrator,
    greenhouse_collector,
    lever_collector,
    ashby_collector
):
    assert orchestrator.find_collector(GREENHOUSE_URL) is greenhouse_collector
    assert orchestrator.find_collector(LEVER_URL) is lever_collector
    assert orchestrator.find_collector(ASHBY_URL) is ashby_collector


# Test that finding a collector for an unsupported url returns None.
def test_find_unsupported_collector(orchestrator):
    assert orchestrator.find_collector(UNSUPPORTED_URL) is None


# Test that finding a collector when no collectors exist returns None.
def test_find_collector_empty_list():
    orchestrator = CollectionOrchestrator([])

    assert orchestrator.find_collector(GREENHOUSE_URL) is None


# Test that the first supporting collector is returned when multiple collectors support the url.
def test_find_first_supporting_collector():
    first_collector = Mock(spec=JobCollector)
    second_collector = Mock(spec=JobCollector)

    first_collector.supports.return_value = True
    second_collector.supports.return_value = True

    orchestrator = CollectionOrchestrator([
        first_collector,
        second_collector
    ])

    assert orchestrator.find_collector(GREENHOUSE_URL) is first_collector
    second_collector.supports.assert_not_called()


# Test that finding a collector does not collect job data.
def test_find_collector_does_not_collect(orchestrator, greenhouse_collector):
    orchestrator.find_collector(GREENHOUSE_URL)

    greenhouse_collector.collect.assert_not_called()


# Test that collecting a job posting returns the expected result.
def test_collect(
    orchestrator,
    greenhouse_posting,
    lever_posting,
    ashby_posting
):
    assert orchestrator.collect(GREENHOUSE_URL) == greenhouse_posting
    assert orchestrator.collect(LEVER_URL) == lever_posting
    assert orchestrator.collect(ASHBY_URL) == ashby_posting


# Test that collecting a job posting only uses the correct collector.
def test_collect_uses_correct_collector(
    orchestrator,
    greenhouse_collector,
    lever_collector,
    ashby_collector
):
    orchestrator.collect(LEVER_URL)

    lever_collector.collect.assert_called_once_with(LEVER_URL)
    greenhouse_collector.collect.assert_not_called()
    ashby_collector.collect.assert_not_called()


# Test that collecting an unsupported url raises an appropriate error.
def test_collect_unsupported_url(orchestrator):
    with pytest.raises(ValueError):
        orchestrator.collect(UNSUPPORTED_URL)


# Test that collecting a job when no collectors exist raises an appropriate error.
def test_collect_no_collectors():
    orchestrator = CollectionOrchestrator([])

    with pytest.raises(ValueError):
        orchestrator.collect(GREENHOUSE_URL)


# Test that collecting a list of supported urls returns all job postings.
def test_collect_all(
    orchestrator,
    greenhouse_posting,
    lever_posting,
    ashby_posting
):
    result = orchestrator.collect_all([
        GREENHOUSE_URL,
        LEVER_URL,
        ASHBY_URL
    ])

    expected = CollectionResult(
        [
            greenhouse_posting,
            lever_posting,
            ashby_posting
        ],
        []
    )

    assert result == expected


# Test that collecting an empty list of urls returns an empty result.
def test_collect_all_empty_list(orchestrator):
    assert orchestrator.collect_all([]) == CollectionResult([], [])


# Test that collecting multiple jobs continues when an unsupported url is encountered.
def test_collect_all_unsupported_url(
    orchestrator,
    greenhouse_posting,
    lever_posting
):
    result = orchestrator.collect_all([
        GREENHOUSE_URL,
        UNSUPPORTED_URL,
        LEVER_URL
    ])

    assert result.postings == [
        greenhouse_posting,
        lever_posting
    ]

    assert len(result.failures) == 1
    assert result.failures[0].url == UNSUPPORTED_URL
    assert result.failures[0].reason


@pytest.mark.parametrize("exception", [
    ValueError("Job is missing."),
    httpx.ConnectError("Simulated connection failure."),
    httpx.ReadTimeout("Simulated timeout."),
    KeyError("title"),
    httpx.HTTPStatusError(
        "Job not found.",
        request=httpx.Request("GET", LEVER_URL),
        response=httpx.Response(404)
    )
])
# Test that collecting multiple jobs continues when a collector raises an error.
def test_collect_all_collection_failure(
    orchestrator,
    lever_collector,
    greenhouse_posting,
    ashby_posting,
    exception
):
    lever_collector.collect.side_effect = exception

    result = orchestrator.collect_all([
        GREENHOUSE_URL,
        LEVER_URL,
        ASHBY_URL
    ])

    expected = CollectionResult(
        [
            greenhouse_posting,
            ashby_posting
        ],
        [
            CollectionFailure(LEVER_URL, str(exception))
        ]
    )

    assert result == expected


# Test that collecting multiple jobs records multiple collection failures.
def test_collect_all_multiple_failures(
    orchestrator,
    greenhouse_collector,
    lever_collector,
    ashby_posting
):
    greenhouse_collector.collect.side_effect = ValueError("Job is missing.")
    lever_collector.collect.side_effect = httpx.ReadTimeout("Request timed out.")

    result = orchestrator.collect_all([
        GREENHOUSE_URL,
        LEVER_URL,
        ASHBY_URL
    ])

    expected = CollectionResult(
        [ashby_posting],
        [
            CollectionFailure(GREENHOUSE_URL, "Job is missing."),
            CollectionFailure(LEVER_URL, "Request timed out.")
        ]
    )

    assert result == expected


# Test that collecting multiple jobs returns no postings when all collections fail.
def test_collect_all_all_failures(
    orchestrator,
    greenhouse_collector,
    lever_collector
):
    greenhouse_collector.collect.side_effect = ValueError("Job is missing.")
    lever_collector.collect.side_effect = ValueError("Job is missing.")

    result = orchestrator.collect_all([
        GREENHOUSE_URL,
        LEVER_URL
    ])

    expected = CollectionResult(
        [],
        [
            CollectionFailure(GREENHOUSE_URL, "Job is missing."),
            CollectionFailure(LEVER_URL, "Job is missing.")
        ]
    )

    assert result == expected


# Test that unexpected programming errors are not silently caught.
def test_collect_all_unexpected_exception(orchestrator, greenhouse_collector):
    greenhouse_collector.collect.side_effect = RuntimeError("Unexpected error.")

    with pytest.raises(RuntimeError):
        orchestrator.collect_all([
            GREENHOUSE_URL,
            LEVER_URL
        ])



# concurrency tests
@pytest.fixture
# Fixture for job postings used in concurrent collection.
def concurrent_postings():
    return [
        JobPosting(
            str(i),
            "greenhouse",
            f"Software Developer {i}",
            "Example Company",
            "Toronto, Ontario",
            "Experience with Python",
            f"https://boards.greenhouse.io/example/jobs/{i}",
            None,
            None
        )
        for i in range(1, 7)
    ]


@pytest.mark.parametrize("max_workers", [
    0,
    -1,
    -10,
    1.5,
    "5",
    True,
    False,
    None
])
# Test that the orchestrator rejects invalid worker counts.
def test_invalid_max_workers(max_workers):
    with pytest.raises(ValueError):
        CollectionOrchestrator([], max_workers=max_workers)


@pytest.mark.parametrize("max_workers", [1, 2, 5, 10])
# Test that the orchestrator accepts valid worker counts.
def test_valid_max_workers(max_workers):
    orchestrator = CollectionOrchestrator([], max_workers=max_workers)

    assert orchestrator.max_workers == max_workers


# Test that the default worker count is correct.
def test_default_max_workers():
    orchestrator = CollectionOrchestrator([])

    assert orchestrator.max_workers == 5


# Test that collection tasks can execute concurrently.
def test_collect_all_concurrently(concurrent_postings):
    postings = concurrent_postings[:2]
    barrier = Barrier(2)

    def mock_collect(url):
        barrier.wait(timeout=5)

        return next(posting for posting in postings if posting.url == url)

    collector = Mock(spec=JobCollector)
    collector.supports.return_value = True
    collector.collect.side_effect = mock_collect

    orchestrator = CollectionOrchestrator(
        [collector],
        max_workers=2
    )

    result = orchestrator.collect_all([
        posting.url for posting in postings
    ])

    assert result.postings == postings
    assert result.failures == []


# Test that the number of concurrent tasks does not exceed the worker limit.
def test_collect_all_worker_limit(concurrent_postings):
    lock = Lock()
    active_workers = 0
    peak_workers = 0

    def mock_collect(url):
        nonlocal active_workers, peak_workers

        with lock:
            active_workers += 1
            peak_workers = max(peak_workers, active_workers)

        try:
            sleep(0.05)

            return next(
                posting for posting in concurrent_postings
                if posting.url == url
            )
        finally:
            with lock:
                active_workers -= 1

    collector = Mock(spec=JobCollector)
    collector.supports.return_value = True
    collector.collect.side_effect = mock_collect

    orchestrator = CollectionOrchestrator(
        [collector],
        max_workers=2
    )

    result = orchestrator.collect_all([
        posting.url for posting in concurrent_postings
    ])

    assert peak_workers <= 2
    assert active_workers == 0
    assert result.postings == concurrent_postings
    assert result.failures == []


# Test that collection preserves the original ordering when tasks finish out of order.
def test_collect_all_preserves_order(concurrent_postings):
    first, second = concurrent_postings[:2]
    second_completed = Event()
    completion_order = []

    def mock_collect(url):
        if url == first.url:
            assert second_completed.wait(timeout=5)

            completion_order.append(first.url)
            return first

        completion_order.append(second.url)
        second_completed.set()

        return second

    collector = Mock(spec=JobCollector)
    collector.supports.return_value = True
    collector.collect.side_effect = mock_collect

    orchestrator = CollectionOrchestrator(
        [collector],
        max_workers=2
    )

    result = orchestrator.collect_all([
        first.url,
        second.url
    ])

    assert completion_order == [second.url, first.url]
    assert result.postings == [first, second]
    assert result.failures == []


# Test that concurrent collection works with a single worker.
def test_collect_all_single_worker(concurrent_postings):
    def mock_collect(url):
        return next(
            posting for posting in concurrent_postings
            if posting.url == url
        )

    collector = Mock(spec=JobCollector)
    collector.supports.return_value = True
    collector.collect.side_effect = mock_collect

    orchestrator = CollectionOrchestrator(
        [collector],
        max_workers=1
    )

    result = orchestrator.collect_all([
        posting.url for posting in concurrent_postings
    ])

    assert result.postings == concurrent_postings
    assert result.failures == []


# Test that concurrent collection still removes duplicate postings.
def test_collect_all_deduplication(concurrent_postings):
    first, second = concurrent_postings[:2]

    duplicate = replace(
        first,
        url=first.url + "?source=Indeed"
    )

    postings = [first, second, duplicate]

    def mock_collect(url):
        return next(posting for posting in postings if posting.url == url)

    collector = Mock(spec=JobCollector)
    collector.supports.return_value = True
    collector.collect.side_effect = mock_collect

    orchestrator = CollectionOrchestrator(
        [collector],
        max_workers=2
    )

    result = orchestrator.collect_all([
        posting.url for posting in postings
    ])

    assert result.postings == [first, second]
    assert result.failures == []
    assert collector.collect.call_count == 3