import pytest

from analysis.base import SkillExtractor
from analysis.dictionary import DictionaryExtractor


@pytest.fixture(scope="module")
# Fixture for a dictionary extractor using a controlled vocabulary.
def extractor():
    return DictionaryExtractor(
        aliases={
            "Python": ["python", "python3"],
            "Java": ["java"],
            "JavaScript": ["javascript"],
            "PostgreSQL": ["postgresql", "postgres"],
            "Spring Boot": ["spring boot", "springboot"],
            "Docker": ["docker"],
            "C++": ["c++", "cpp"],
            "C#": ["c#", "csharp"],
            "Node.js": ["node.js", "nodejs"],
            ".NET": [".net", "dotnet"]
        },
        special_patterns={
            "C": [
                r"(?<![\w-])C(?![\w+#-])"
            ],
            "JavaScript": [
                r"(?<![\w.])JS(?!\w)"
            ]
        }
    )


# Test that the dictionary extractor implements the skill extractor interface.
def test_extractor_type(extractor):
    assert isinstance(extractor, SkillExtractor)


# Test that extracting skills from an empty description returns an empty set.
def test_extract_empty_description(extractor):
    assert extractor.extract("") == set()


# Test that extracting skills from a description containing only whitespace works.
def test_extract_whitespace_description(extractor):
    assert extractor.extract(" \n\t ") == set()


# Test that extracting skills from a description with no known skills returns an empty set.
def test_extract_no_skills(extractor):
    assert extractor.extract("We are looking for a motivated individual.") == set()


# Test that a single skill can be extracted.
def test_extract_single_skill(extractor):
    assert extractor.extract("Experience with Python") == {"Python"}


# Test that multiple skills can be extracted.
def test_extract_multiple_skills(extractor):
    description = "Experience with Python, Java and Docker."

    assert extractor.extract(description) == {
        "Python",
        "Java",
        "Docker"
    }


# Test that regular aliases are matched case insensitively.
def test_extract_case_insensitive(extractor):
    description = "Experience with pYtHoN, JAVA and docker."

    assert extractor.extract(description) == {
        "Python",
        "Java",
        "Docker"
    }


# Test that multiple occurrences of the same skill only produce one result.
def test_extract_duplicate_skills(extractor):
    description = "Python, Python, python and PYTHON."

    assert extractor.extract(description) == {"Python"}


@pytest.mark.parametrize("description, expected", [
    ("postgres", {"PostgreSQL"}),
    ("postgresql", {"PostgreSQL"}),
    ("python3", {"Python"}),
    ("springboot", {"Spring Boot"}),
    ("nodejs", {"Node.js"}),
    ("cpp", {"C++"}),
    ("csharp", {"C#"}),
    ("dotnet", {".NET"})
])
# Test that aliases are mapped to the appropriate standardized skill names.
def test_extract_aliases(extractor, description, expected):
    assert extractor.extract(description) == expected


# Test that multiple aliases of the same skill produce a single result.
def test_extract_duplicate_aliases(extractor):
    description = "Experience with PostgreSQL, postgres and POSTGRESQL."

    assert extractor.extract(description) == {"PostgreSQL"}


# Test that multi-word skills can be extracted.
def test_extract_multi_word_skills(extractor):
    assert extractor.extract("Experience with Spring Boot") == {
        "Spring Boot"
    }


@pytest.mark.parametrize("description", [
    "Python,",
    "Python.",
    "(Python)",
    "[Python]",
    "Python:",
    "Python;",
    "Python!",
    "Python?",
    '"Python"',
    "'Python'",
    "Python-based",
    "Python\n",
    "Python\t"
])
# Test that surrounding punctuation and whitespace do not prevent matching.
def test_extract_surrounding_punctuation(extractor, description):
    assert extractor.extract(description) == {"Python"}


# Test that skills separated by newlines can be extracted.
def test_extract_multiline_description(extractor):
    description = (
        "Requirements:\n"
        "- Python\n"
        "- Java\n"
        "- Docker\n"
        "- PostgreSQL\n"
    )

    assert extractor.extract(description) == {
        "Python",
        "Java",
        "Docker",
        "PostgreSQL"
    }


# Test that a skill is not extracted from another skill containing its name.
def test_extract_overlapping_skill_names(extractor):
    assert extractor.extract("JavaScript") == {"JavaScript"}


# Test that overlapping skills can both be extracted when explicitly mentioned.
def test_extract_overlapping_skills_together(extractor):
    assert extractor.extract("Java and JavaScript") == {
        "Java",
        "JavaScript"
    }


@pytest.mark.parametrize("description", [
    "MyPython",
    "PythonDeveloper",
    "JavaScriptDeveloper",
    "Dockerized",
    "abcPython123",
    "Python_internal"
])
# Test that skills embedded inside other words are not matched.
def test_extract_partial_words(extractor, description):
    assert extractor.extract(description) == set()


# Test that skills containing special regex characters are extracted correctly.
def test_extract_special_characters(extractor):
    description = "Experience with C++, C# and .NET."

    assert extractor.extract(description) == {
        "C++",
        "C#",
        ".NET"
    }


# Test that regex characters contained in aliases are treated literally.
def test_extract_literal_dot(extractor):
    assert extractor.extract("NodeXjs") == set()


# Test that specialized regex patterns are used during extraction.
def test_extract_special_patterns(extractor):
    assert extractor.extract("Experience with C") == {"C"}


# Test that specialized patterns are case sensitive by default.
def test_extract_case_sensitive_patterns(extractor):
    assert extractor.extract("c and js") == set()


# Test that specialized patterns do not produce incorrect matches.
def test_extract_special_pattern_false_positives(extractor):
    assert extractor.extract("C++ and C#") == {
        "C++",
        "C#"
    }


# Test that a skill can have both regular aliases and specialized patterns.
def test_extract_combined_patterns(extractor):
    assert extractor.extract("JavaScript") == {"JavaScript"}
    assert extractor.extract("JS") == {"JavaScript"}


# Test that regular and specialized patterns do not produce duplicate skills.
def test_extract_combined_pattern_duplicates(extractor):
    assert extractor.extract("JavaScript and JS") == {
        "JavaScript"
    }


# Test that custom aliases can be supplied to the extractor.
def test_custom_aliases():
    extractor = DictionaryExtractor(
        aliases={
            "Custom Skill": ["custom", "custom skill"]
        },
        special_patterns={}
    )

    assert extractor.extract("Experience with custom") == {
        "Custom Skill"
    }


# Test that custom specialized patterns can be supplied to the extractor.
def test_custom_special_patterns():
    extractor = DictionaryExtractor(
        aliases={},
        special_patterns={
            "Custom Skill": [r"\bCUSTOM\b"]
        }
    )

    assert extractor.extract("Experience with CUSTOM") == {
        "Custom Skill"
    }


# Test that an explicitly empty vocabulary does not load the default vocabulary.
def test_empty_vocabulary():
    extractor = DictionaryExtractor(
        aliases={},
        special_patterns={}
    )

    assert extractor.extract("Python, Java, C++ and Docker") == set()


# Test that an empty alias list is handled correctly.
def test_empty_alias_list():
    extractor = DictionaryExtractor(
        aliases={
            "Python": []
        },
        special_patterns={}
    )

    assert extractor.extract("Python") == set()


# Test that an empty specialized pattern list is handled correctly.
def test_empty_special_pattern_list():
    extractor = DictionaryExtractor(
        aliases={},
        special_patterns={
            "C": []
        }
    )

    assert extractor.extract("C") == set()


# Test that specialized patterns can match independently of regular aliases.
def test_special_patterns_without_aliases():
    extractor = DictionaryExtractor(
        aliases={},
        special_patterns={
            "C": [r"(?<![\w-])C(?![\w+#-])"]
        }
    )

    assert extractor.extract("C and Python") == {"C"}


# Test that the extractor returns a set rather than a list.
def test_extract_return_type(extractor):
    result = extractor.extract("Python and Java")

    assert isinstance(result, set)


# Test that consecutive extractions do not retain previously discovered skills.
def test_extract_independent_calls(extractor):
    assert extractor.extract("Python") == {"Python"}
    assert extractor.extract("Java") == {"Java"}
    assert extractor.extract("") == set()