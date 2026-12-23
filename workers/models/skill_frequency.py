from dataclasses import dataclass

@dataclass
class SkillFrequency:
    """ A record of how often a skill has appeared.

    Attributes:
        skill: The skill found.
        count: How many posts of the current search this skill has been found in.
    """
    skill:str
    count: int
