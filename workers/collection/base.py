from abc import ABC, abstractmethod
from models.job_posting import JobPosting

class JobCollector(ABC):
    """Abstract interface for job discovery providers."""
    @abstractmethod
    def supports(self,  url: str) -> bool:
        """ 
        Determines if this collector type supports this URL.

        Args:
            url: The url that should be checked if it matches this collector type.

        Returns:
            Whether or not the url matches this type.
        """
        pass

    @abstractmethod
    def collect(self,  url: str) -> JobPosting:
        """ 
        Retrieves job posting data and converts it to standard data model.

        Args:
            url: The url that we are retrieving data from.

        Returns:
            A standardized job posting data object with the collected info.
        """
        pass














