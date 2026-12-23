import pytest

from unittest.mock import Mock, call

from analysis.base import SkillExtractor
from analysis.analyzer import SkillAnalyzer
from analysis.dictionary import DictionaryExtractor
from models.job_posting import JobPosting
from models.analysis_result import AnalysisResult


@pytest.fixture
# Fixture for job postings.
def postings():
    return [
        JobPosting(
            "1",
            "greenhouse",
            "Software Developer",
            "Example Company",
            "Toronto, Ontario",
            "Experience with Python, Java and Docker.",
            "https://boards.greenhouse.io/example/jobs/1",
            None,
            None
        ),
        JobPosting(
            "2",
            "greenhouse",
            "Backend Developer",
            "Example Company",
            "Toronto, Ontario",
            "Experience with Python, SQL and Docker.",
            "https://boards.greenhouse.io/example/jobs/2",
            None,
            None
        ),
        JobPosting(
            "3",
            "greenhouse",
            "Software Engineer",
            "Example Company",
            "Toronto, Ontario",
            "Experience with Python and SQL.",
            "https://boards.greenhouse.io/example/jobs/3",
            None,
            None
        )
    ]


@pytest.fixture
# Fixture for a mocked skill extractor.
def extractor():
    return Mock(spec=SkillExtractor)


@pytest.fixture
# Fixture for the skill analyzer.
def analyzer(extractor):
    return SkillAnalyzer(extractor)


# Test that analyzing an empty list returns an empty analysis result.
def test_analyze_empty_postings(analyzer, extractor):
    result = analyzer.analyze([])

    assert result == AnalysisResult(0, {})
    extractor.extract.assert_not_called()


# Test that analyzing a single posting containing one skill works.
def test_analyze_single_skill(analyzer, extractor, postings):
    extractor.extract.return_value = {"Python"}

    result = analyzer.analyze([postings[0]])

    assert result == AnalysisResult(
        1,
        {"Python": 1}
    )


# Test that analyzing a single posting containing multiple skills works.
def test_analyze_multiple_skills(analyzer, extractor, postings):
    extractor.extract.return_value = {
        "Python",
        "Java",
        "Docker"
    }

    result = analyzer.analyze([postings[0]])

    assert result == AnalysisResult(
        1,
        {
            "Python": 1,
            "Java": 1,
            "Docker": 1
        }
    )


# Test that skill frequencies are correctly counted across multiple postings.
def test_analyze_multiple_postings(analyzer, extractor, postings):
    extractor.extract.side_effect = [
        {"Python", "Java", "Docker"},
        {"Python", "SQL", "Docker"},
        {"Python", "SQL"}
    ]

    result = analyzer.analyze(postings)

    assert result == AnalysisResult(
        3,
        {
            "Python": 3,
            "Java": 1,
            "Docker": 2,
            "SQL": 2
        }
    )


# Test that different skills appearing in different postings are counted correctly.
def test_analyze_unique_skills(analyzer, extractor, postings):
    extractor.extract.side_effect = [
        {"Python"},
        {"Java"},
        {"Docker"}
    ]

    result = analyzer.analyze(postings)

    assert result == AnalysisResult(
        3,
        {
            "Python": 1,
            "Java": 1,
            "Docker": 1
        }
    )


# Test that a skill appearing in every posting has the correct frequency.
def test_analyze_shared_skill(analyzer, extractor, postings):
    extractor.extract.return_value = {"Python"}

    result = analyzer.analyze(postings)

    assert result == AnalysisResult(
        3,
        {"Python": 3}
    )


# Test that analyzing postings containing no recognized skills works.
def test_analyze_no_skills(analyzer, extractor, postings):
    extractor.extract.return_value = set()

    result = analyzer.analyze(postings)

    assert result == AnalysisResult(3, {})


# Test that postings without recognized skills still contribute to the total.
def test_analyze_some_postings_without_skills(analyzer, extractor, postings):
    extractor.extract.side_effect = [
        {"Python", "Java"},
        set(),
        {"Python"}
    ]

    result = analyzer.analyze(postings)

    assert result == AnalysisResult(
        3,
        {
            "Python": 2,
            "Java": 1
        }
    )


# Test that the skill extractor receives the description of each posting.
def test_analyze_extractor_arguments(analyzer, extractor, postings):
    extractor.extract.return_value = set()

    analyzer.analyze(postings)

    assert extractor.extract.call_args_list == [
        call(postings[0].description),
        call(postings[1].description),
        call(postings[2].description)
    ]


# Test that the skill extractor is called exactly once for each posting.
def test_analyze_extractor_call_count(analyzer, extractor, postings):
    extractor.extract.return_value = {"Python"}

    analyzer.analyze(postings)

    assert extractor.extract.call_count == len(postings)


# Test that consecutive analyses do not retain previously counted skills.
def test_analyze_independent_calls(analyzer, extractor, postings):
    extractor.extract.return_value = {"Python"}

    first_result = analyzer.analyze([postings[0]])

    extractor.extract.return_value = {"Java"}

    second_result = analyzer.analyze([postings[1]])

    assert first_result == AnalysisResult(
        1,
        {"Python": 1}
    )

    assert second_result == AnalysisResult(
        1,
        {"Java": 1}
    )


# Test that analyzing an empty list after a previous analysis returns an empty result.
def test_analyze_empty_after_previous_call(analyzer, extractor, postings):
    extractor.extract.return_value = {"Python"}

    analyzer.analyze(postings)

    assert analyzer.analyze([]) == AnalysisResult(0, {})


# Test that each analysis returns a new result and frequency dictionary.
def test_analyze_returns_new_result(analyzer, extractor, postings):
    extractor.extract.return_value = {"Python"}

    first_result = analyzer.analyze(postings)
    second_result = analyzer.analyze(postings)

    assert first_result == second_result
    assert first_result is not second_result
    assert first_result.frequencies is not second_result.frequencies


# Test that the analysis returns a dictionary of skill frequencies.
def test_analyze_frequency_type(analyzer, extractor, postings):
    extractor.extract.return_value = {"Python"}

    result = analyzer.analyze(postings)

    assert type(result.frequencies) is dict


# Test that exceptions raised by the skill extractor are propagated.
def test_analyze_extractor_failure(analyzer, extractor, postings):
    extractor.extract.side_effect = ValueError("Extraction failed.")

    with pytest.raises(ValueError, match="Extraction failed."):
        analyzer.analyze(postings)


# Test that the analyzer works with the dictionary extractor.
def test_analyze_dictionary_extractor(postings):
    extractor = DictionaryExtractor(
        aliases={
            "Python": ["python"],
            "Java": ["java"],
            "Docker": ["docker"],
            "SQL": ["sql"]
        },
        special_patterns={}
    )

    analyzer = SkillAnalyzer(extractor)

    result = analyzer.analyze(postings)

    assert result == AnalysisResult(
        3,
        {
            "Python": 3,
            "Java": 1,
            "Docker": 2,
            "SQL": 2
        }
    )


# Test that repeated mentions of a skill within a single description are counted once.
def test_analyze_duplicate_skill_mentions():
    posting = JobPosting(
        "1",
        "greenhouse",
        "Software Developer",
        "Example Company",
        "Toronto, Ontario",
        "Python experience required. Strong Python skills. Knowledge of python3.",
        "https://boards.greenhouse.io/example/jobs/1",
        None,
        None
    )

    extractor = DictionaryExtractor(
        aliases={
            "Python": ["python", "python3"]
        },
        special_patterns={}
    )

    analyzer = SkillAnalyzer(extractor)

    assert analyzer.analyze([posting]) == AnalysisResult(
        1,
        {"Python": 1}
    )