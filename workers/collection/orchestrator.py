import httpx
from collection.base import JobCollector
from collection.deduplication import deduplicate_postings
from models.job_posting import JobPosting
from models.collection_result import CollectionFailure, CollectionResult
from concurrent.futures import ThreadPoolExecutor

class CollectionOrchestrator:
    """ Orchestrator for choosing which collector to use given a domain."""
    def __init__(self, collectors: list[JobCollector], max_workers: int = 5):
        if type(max_workers) is not int  or max_workers < 1:
            raise ValueError("max_workers must be a positive integer.")
        self.collectors = collectors
        self.max_workers = max_workers

    def find_collector(self, url: str) -> JobCollector | None:
        """ Returns the correct collector if one exists.

        Args:
            url: The url we are trying to find a collector for.

        Returns:
            A the correct Collector, otherwise nothing
        """
        for collector in self.collectors:
            if collector.supports(url):
                return collector

        return None


    def collect(self, url: str) -> JobPosting:
        """ Returns a posting retrieved from a url.

        Args:
            url: The url we are trying to make a job posting out of.

        Returns:
            The newly made job posting.
        """
        collector = self.find_collector(url)
        if collector is None:
            raise ValueError(f"No collector supports URL: {url}")

        return collector.collect(url)


    def collect_all(self, urls: list[str]) -> CollectionResult:
        """ Returns a list of postings and failures retrieved from a list of urls.

        Args:
            urls: The urls we are trying to make job postings out of.

        Returns:
            A collections of successful and failed job postings.
        """
        postings = []
        failures = []  
        futures = []

        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:

            for url in urls:
                try:
                    future = executor.submit(self.collect, url)
                    futures.append((url, future))

                except (ValueError, httpx.HTTPStatusError, httpx.RequestError, KeyError) as e:
                    failures.append(CollectionFailure(url, str(e)))

            for url, future in futures:
                try:
                    postings.append(future.result())

                except (ValueError, httpx.HTTPStatusError, httpx.RequestError, KeyError) as e:
                    failures.append(CollectionFailure(url, str(e)))
                    
            return CollectionResult(deduplicate_postings(postings), failures)