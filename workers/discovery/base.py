from abc import ABC, abstractmethod
from models.search_result import SearchResult

class SearchProvider(ABC):
    """Abstract interface for job discovery providers."""
    @abstractmethod
    def search(
            self, 
            keywords: str, 
            location: str, 
            seniority: str = "", 
            limit: int = 10
    ) -> list[SearchResult]:
        """ 
        Abstract class for discovering job postings.

        Args:
            keywords: Job title or search phrase.
            location: Location of the job.
            seniority: Whether the role is for junior, seniors, or neither.
            limit: Maximum number of search results.

        Returns:
            A list of standardized search result objects.
        """
        pass















