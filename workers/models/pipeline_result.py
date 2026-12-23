from dataclasses import dataclass
from models.collection_result import CollectionFailure
from models.analysis_result import AnalysisResult
from models.job_posting import JobPosting

@dataclass
class PipelineResult:
    """ The final result of the complete search pipeline.

    Attributes:
        postings: Accepted postings.
        failures: Postings that failed to be collected.
        excluded_count: How many postings were rejected.
        analysis: The skill frequency.
    """
    postings: list[JobPosting]
    failures: list[CollectionFailure]
    excluded_count: int
    analysis: AnalysisResult