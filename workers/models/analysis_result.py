from dataclasses import dataclass
from models.skill_frequency import SkillFrequency

@dataclass
class AnalysisResult:
    """ A record of how often a skill has appeared.

    Attributes:
        total_postings: The amount of postings involved in the search.
        frequencies: A list of how frequent certain skills were in the search.
    """
    total_postings: int
    frequencies: dict[str, int]
