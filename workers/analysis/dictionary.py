import re
from analysis.base import SkillExtractor
from analysis.vocab import SKILL_ALIASES, SPECIAL_SKILL_PATTERNS

class DictionaryExtractor(SkillExtractor):
    """ Extractor for descriptions using a fixed dictionary of terms. """
    def __init__(
        self,
        aliases: dict[str, list[str]] | None = None,
        special_patterns: dict[str, list[str]] | None = None
    ):
        """
        Initializes the dictionary extractor and compiles its matching regex patterns.

        Args:
            aliases: Dictionary mapping skills to their aliases.
            special_patterns: Dictionary mapping skills to specialized regex patterns (for oddly named skills like C, Go, R).
        """
        aliases = SKILL_ALIASES if aliases is None else aliases
        special_patterns = SPECIAL_SKILL_PATTERNS if special_patterns is None else special_patterns

        self.patterns: dict[str, list[re.Pattern]] = {}

        # compile standardized alias matching patterns.
        for skill, skill_aliases in aliases.items():
            for alias in skill_aliases:
                pattern = rf"(?<!\w){re.escape(alias)}(?!\w)"

                self.patterns.setdefault(skill, []).append(
                    re.compile(pattern, re.IGNORECASE)
                )

        # compile specialized matching patterns.
        for skill, skill_patterns in special_patterns.items():
            for pattern in skill_patterns:
                self.patterns.setdefault(skill, []).append(
                    re.compile(pattern)
                )

    def extract(self, description: str) -> set[str]:
        discovered_terms = set()

        for skill, patterns in self.patterns.items():
            for pattern in patterns:
                if pattern.search(description):
                    discovered_terms.add(skill)
                    break

        return discovered_terms