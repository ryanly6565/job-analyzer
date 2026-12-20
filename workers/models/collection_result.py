from models.job_posting import JobPosting
from dataclasses import dataclass

@dataclass
class CollectionFailure:
    """ A failure to collect a job posting from a url.

    Attributes:
        url: The url that failed.
        reason: The reason the url failed.
    """
    url: str
    reason: str

@dataclass
class CollectionResult:
    """ A collection of JobPosting and failures resulting from trying to resolve a search query.

    Attributes:
        postings: A list of successfully resolved JobPostings.
        failures: A list of failed JobPostings.
    """
    postings: list[JobPosting]
    failures: list[CollectionFailure]
