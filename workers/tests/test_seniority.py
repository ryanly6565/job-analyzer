import pytest

from filtering.seniority import matches_seniority, SENIORITY_EXCLUSIONS


@pytest.mark.parametrize("posting_title", [
    "Junior Software Developer",
    "Junior Software Engineer",
    "Software Developer",
    "Software Engineer I",
    "Associate Software Engineer",
    "Entry-Level Software Developer",
    "Entry Level Software Engineer",
    "New Graduate Software Engineer",
    "Early Career Full Stack Engineer",
    "Software Engineering Intern",
    "Member of Technical Staff",
    "Junior Product Manager"
])
# Test that compatible and ambiguous junior job titles are accepted.
def test_matches_junior_seniority(posting_title):
    assert matches_seniority(posting_title, "junior") is True


@pytest.mark.parametrize("posting_title", [
    "Senior Software Developer",
    "Senior Software Engineer",
    "Sr. Software Engineer",
    "Sr Software Developer",
    "Principal Software Engineer",
    "Distinguished Engineer",
    "Staff Engineer",
    "Staff Software Engineer",
    "Staff Backend Engineer",
    "Technical Lead",
    "Tech Lead",
    "Team Lead",
    "Lead Developer",
    "Lead Software Engineer",
    "Engineering Manager",
    "Software Development Manager",
    "Director of Engineering",
    "Head of Engineering",
    "VP of Engineering",
    "Vice President of Engineering",
    "Chief Technology Officer",
    "CTO",
    "Mid-Level Software Engineer",
    "Mid Level Developer",
    "Intermediate Software Developer"
])
# Test that incompatible senior and mid-level titles are rejected for junior searches.
def test_non_matching_junior_seniority(posting_title):
    assert matches_seniority(posting_title, "junior") is False


@pytest.mark.parametrize("posting_title", [
    "Software Developer",
    "Software Engineer",
    "Backend Developer",
    "Mid-Level Software Developer",
    "Mid Level Software Engineer",
    "Intermediate Software Developer",
    "Full Stack Engineer",
    "Member of Technical Staff"
])
# Test that compatible and ambiguous mid-level job titles are accepted.
def test_matches_mid_seniority(posting_title):
    assert matches_seniority(posting_title, "mid") is True


@pytest.mark.parametrize("posting_title", [
    "Junior Software Developer",
    "Jr. Software Engineer",
    "Entry-Level Software Engineer",
    "New Grad Software Developer",
    "New Graduate Software Engineer",
    "Early Career Software Engineer",
    "Software Engineering Intern",
    "Software Development Internship",
    "Software Engineering Co-op",
    "Software Developer Trainee",
    "Software Developer Apprentice",
    "Senior Software Engineer",
    "Principal Software Engineer",
    "Staff Software Engineer",
    "Technical Lead",
    "Engineering Manager"
])
# Test that incompatible entry-level and senior titles are rejected for mid-level searches.
def test_non_matching_mid_seniority(posting_title):
    assert matches_seniority(posting_title, "mid") is False


@pytest.mark.parametrize("posting_title", [
    "Senior Software Engineer",
    "Sr. Backend Developer",
    "Principal Software Engineer",
    "Staff Software Engineer",
    "Technical Lead",
    "Lead Software Developer",
    "Engineering Manager",
    "Director of Engineering",
    "Software Developer",
    "Backend Engineer",
    "Member of Technical Staff"
])
# Test that compatible and ambiguous senior job titles are accepted.
def test_matches_senior_seniority(posting_title):
    assert matches_seniority(posting_title, "senior") is True


@pytest.mark.parametrize("posting_title", [
    "Junior Software Developer",
    "Jr. Software Engineer",
    "Entry-Level Software Developer",
    "Entry Level Software Engineer",
    "New Grad Software Engineer",
    "Recent Graduate Software Developer",
    "Early Career Software Engineer",
    "Software Engineering Intern",
    "Software Engineering Internship",
    "Software Developer Co-op",
    "Software Developer Trainee",
    "Software Developer Apprentice",
    "Mid-Level Software Engineer",
    "Mid Level Developer",
    "Intermediate Software Engineer"
])
# Test that incompatible entry-level and mid-level titles are rejected for senior searches.
def test_non_matching_senior_seniority(posting_title):
    assert matches_seniority(posting_title, "senior") is False


@pytest.mark.parametrize("requested_seniority", [
    "",
    " ",
    "  ",
    "\t",
    "\n"
])
# Test that an empty seniority requirement accepts all postings.
def test_empty_requested_seniority(requested_seniority):
    assert matches_seniority(
        "Senior Software Engineer",
        requested_seniority
    ) is True

    assert matches_seniority(
        "Junior Software Developer",
        requested_seniority
    ) is True


# Test that omitting the seniority requirement accepts all postings.
def test_default_requested_seniority():
    assert matches_seniority("Senior Software Engineer") is True


@pytest.mark.parametrize("requested_seniority", [
    "Junior",
    "JUNIOR",
    "jUnIoR",
    " junior ",
    "\tJunior\n"
])
# Test that requested seniority values are normalized correctly.
def test_requested_seniority_normalization(requested_seniority):
    assert matches_seniority(
        "Software Developer",
        requested_seniority
    ) is True

    assert matches_seniority(
        "Senior Software Developer",
        requested_seniority
    ) is False


@pytest.mark.parametrize("posting_title", [
    "SENIOR SOFTWARE ENGINEER",
    "senior software engineer",
    "SeNiOr Software Engineer",
    "SR. Software Engineer"
])
# Test that exclusion matching is case insensitive.
def test_exclusion_case_insensitive(posting_title):
    assert matches_seniority(posting_title, "junior") is False


@pytest.mark.parametrize("posting_title", [
    "International Software Engineer",
    "Internal Tools Developer",
    "Juniority Systems Engineer"
])
# Test that exclusion terms embedded inside other words are not matched.
def test_exclusion_partial_words(posting_title):
    assert matches_seniority(posting_title, "senior") is True


@pytest.mark.parametrize("posting_title", [
    "(Senior) Software Engineer",
    "Software Developer (Senior)",
    "Senior-Software Engineer",
    "Software Engineer, Senior",
    "Software Engineer - Sr."
])
# Test that punctuation surrounding exclusion terms does not prevent matching.
def test_exclusion_surrounding_punctuation(posting_title):
    assert matches_seniority(posting_title, "junior") is False


@pytest.mark.parametrize("requested_seniority", [
    "expert",
    "advanced",
    "unknown",
    "manager",
    "invalid"
])
# Test that unsupported seniority requirements raise appropriate errors.
def test_invalid_requested_seniority(requested_seniority):
    with pytest.raises(ValueError):
        matches_seniority(
            "Software Developer",
            requested_seniority
        )


@pytest.mark.parametrize("requested_seniority", [
    "junior",
    "mid",
    "senior"
])
# Test that every registered exclusion is rejected for its corresponding seniority.
def test_registered_exclusions(requested_seniority):
    for exclusion in SENIORITY_EXCLUSIONS[requested_seniority]:
        posting_title = f"{exclusion} Software Developer"

        assert matches_seniority(
            posting_title,
            requested_seniority
        ) is False, (
            f"Exclusion '{exclusion}' was accepted "
            f"for seniority '{requested_seniority}'."
        )