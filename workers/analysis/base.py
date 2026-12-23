from abc import ABC, abstractmethod

class SkillExtractor(ABC):
    """Abstract class for extracting software keywords from job descriptions. """
    @abstractmethod
    def extract(self,  description: str) -> set[str]:
        """ 
        Extracts all software related keywords from a job posting description.

        Args:
            description: The job description we are extracting information from.

        Returns:
            A set of keywords found in the description.
        """
        pass














