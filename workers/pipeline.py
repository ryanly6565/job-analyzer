from analysis.analyzer import SkillAnalyzer
from filtering.postings import filter_postings
from models.pipeline_result import PipelineResult

class JobSearchPipeline:
    def __init__(
        self,
        provider: SearchProvider,
        orchestrator: CollectionOrchestrator,
        analyzer: SkillAnalyzer
    ):
        self.provider = provider
        self.orchestrator = orchestrator
        self.analyzer = analyzer

    def run(
        self,
        keywords: str,
        location: str,
        seniority: str = "",
        limit: int = 10
    ) -> PipelineResult:
        """
        Given the job details, seach for job postings and collect the results.

        Args:
            keywords: Job title or search phrase.
            location: Location of the job.
            seniority: Whether the role is for junior, seniors, or neither.
            limit: Maximum number of search results.

        Returns:
            A collection of standardized job postings and failures.
        """
        search_results = self.provider.search(keywords, location, seniority, limit)
        collection_result = self.orchestrator.collect_all([search_result.url for search_result in search_results])

        accepted_postings = filter_postings(collection_result.postings, location, seniority)
        analysis = self.analyzer(accepted_postings)
        excluded_count = len(collection_result.postings) - len(accepted_postings)
        return PipelineResult(accepted_postings, collection_result.failures, excluded_count, analysis)
