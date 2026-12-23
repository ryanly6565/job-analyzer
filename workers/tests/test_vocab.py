import pytest

from analysis.dictionary import DictionaryExtractor
from analysis.vocab import SKILL_ALIASES, SPECIAL_SKILL_PATTERNS


@pytest.fixture(scope="module")
# Fixture for a dictionary extractor using the full vocabulary.
def extractor():
    return DictionaryExtractor()


# Test that the default vocabulary is not empty.
def test_vocabulary_not_empty():
    assert len(SKILL_ALIASES) > 0
    assert len(SPECIAL_SKILL_PATTERNS) > 0


# Test that every skill has at least one valid alias.
def test_vocabulary_aliases():
    for skill, aliases in SKILL_ALIASES.items():
        assert isinstance(skill, str)
        assert skill.strip()
        assert isinstance(aliases, list)
        assert len(aliases) > 0

        for alias in aliases:
            assert isinstance(alias, str)
            assert alias.strip()


# Test that every specialized skill has at least one valid pattern.
def test_vocabulary_special_patterns():
    for skill, patterns in SPECIAL_SKILL_PATTERNS.items():
        assert isinstance(skill, str)
        assert skill.strip()
        assert isinstance(patterns, list)
        assert len(patterns) > 0

        for pattern in patterns:
            assert isinstance(pattern, str)
            assert pattern.strip()


# Test that every registered alias can identify its corresponding standardized skill.
def test_all_vocabulary_aliases(extractor):
    for skill, aliases in SKILL_ALIASES.items():
        for alias in aliases:
            assert skill in extractor.extract(alias), (
                f"Alias '{alias}' failed to match skill '{skill}'."
            )


@pytest.mark.parametrize("description, expected", [
    ("postgres", {"PostgreSQL"}),
    ("postgresql", {"PostgreSQL"}),
    ("reactjs", {"React"}),
    ("react.js", {"React"}),
    ("react js", {"React", "JavaScript"}),
    ("nodejs", {"Node.js"}),
    ("node.js", {"Node.js"}),
    ("nextjs", {"Next.js"}),
    ("k8s", {"Kubernetes"}),
    ("amazon web services", {"AWS"}),
    ("google cloud platform", {"Google Cloud"}),
    ("sklearn", {"scikit-learn"}),
    ("cpp", {"C++"}),
    ("csharp", {"C#"}),
    ("python3", {"Python"}),
    ("springboot", {"Spring Boot"})
])
# Test that common aliases map to their expected standardized skills.
def test_vocabulary_common_aliases(extractor, description, expected):
    assert extractor.extract(description) == expected


@pytest.mark.parametrize("description", [
    "C++11",
    "C++14",
    "C++17",
    "C++20",
    "C++23"
])
# Test that different C++ versions map to the same standardized skill.
def test_vocabulary_cpp_versions(extractor, description):
    assert extractor.extract(description) == {"C++"}


@pytest.mark.parametrize("description", [
    "C",
    "C programming",
    "Experience with C",
    "Proficient in C",
    "Knowledge of C",
    "C developer",
    "(C)"
])
# Test that standalone uppercase C is extracted correctly.
def test_vocabulary_c(extractor, description):
    assert extractor.extract(description) == {"C"}


@pytest.mark.parametrize("description, expected", [
    ("C++", {"C++"}),
    ("C#", {"C#"}),
    ("Objective-C", {"Objective-C"}),
    ("ABC", set()),
    ("CBA", set()),
    ("C-level", set()),
    ("c", set())
])
# Test that the special C pattern avoids incorrect matches.
def test_vocabulary_c_false_positives(extractor, description, expected):
    assert extractor.extract(description) == expected


# Test that C and C++ can both be extracted when explicitly mentioned.
def test_vocabulary_c_and_cpp(extractor):
    assert extractor.extract("C and C++") == {
        "C",
        "C++"
    }


# Test that C and C# can both be extracted when explicitly mentioned.
def test_vocabulary_c_and_csharp(extractor):
    assert extractor.extract("C and C#") == {
        "C",
        "C#"
    }


# Test that C and C++ can be extracted when separated by a slash.
def test_vocabulary_c_cpp_slash(extractor):
    assert extractor.extract("Experience with C/C++") == {
        "C",
        "C++"
    }


@pytest.mark.parametrize("description", [
    "Golang",
    "golang",
    "GOLANG",
    "Go programming",
    "go language",
    "Programming in Go",
    "Experience with Go",
    "Proficient in Go",
    "Knowledge of Go",
    "Familiarity with Go"
])
# Test that the special Go patterns identify the programming language.
def test_vocabulary_go(extractor, description):
    assert extractor.extract(description) == {"Go"}


@pytest.mark.parametrize("description", [
    "Go above and beyond",
    "Ready to go",
    "Go to the office",
    "Go-to-market strategy",
    "Experience with Go-to-market strategies",
    "Going forward",
    "The project is ongoing"
])
# Test that ordinary uses of the word go are not extracted.
def test_vocabulary_go_false_positives(extractor, description):
    assert extractor.extract(description) == set()


@pytest.mark.parametrize("description", [
    "R",
    "(R)",
    "Experience with R",
    "R programming",
    "Knowledge of R"
])
# Test that standalone uppercase R is extracted correctly.
def test_vocabulary_r(extractor, description):
    assert extractor.extract(description) == {"R"}


@pytest.mark.parametrize("description", [
    "R&D",
    "Research and development",
    "R-rated",
    "r"
])
# Test that ordinary uses of the letter R are not extracted.
def test_vocabulary_r_false_positives(extractor, description):
    assert extractor.extract(description) == set()


@pytest.mark.parametrize("description", [
    "JS",
    "js",
    "JavaScript"
])
# Test that JavaScript abbreviations map to the standardized skill name.
def test_vocabulary_javascript_aliases(extractor, description):
    assert extractor.extract(description) == {"JavaScript"}


@pytest.mark.parametrize("description", [
    "TS",
    "ts",
    "TypeScript"
])
# Test that TypeScript abbreviations map to the standardized skill name.
def test_vocabulary_typescript_aliases(extractor, description):
    assert extractor.extract(description) == {"TypeScript"}


# Test that framework names do not incorrectly trigger JavaScript abbreviation matching.
def test_vocabulary_framework_false_positives(extractor):
    description = "Node.js, Vue.js and Next.js"

    assert extractor.extract(description) == {
        "Node.js",
        "Vue.js",
        "Next.js"
    }


@pytest.mark.parametrize("description", [
    "REST",
    "REST API",
    "REST APIs",
    "RESTful API",
    "RESTful APIs",
    "RESTful web services"
])
# Test that REST aliases map to the standardized skill name.
def test_vocabulary_rest(extractor, description):
    assert extractor.extract(description) == {"REST APIs"}


# Test that an ordinary use of the word rest is not extracted.
def test_vocabulary_rest_false_positive(extractor):
    assert extractor.extract("Working with the rest of the team") == set()


# Test that related skills can both be extracted from the same phrase.
def test_vocabulary_related_skills(extractor):
    description = "Experience with React Native and Docker Compose."

    assert extractor.extract(description) == {
        "React",
        "React Native",
        "Docker",
        "Docker Compose"
    }


# Test that SQL and SQL Server are identified as related but distinct skills.
def test_vocabulary_sql_server(extractor):
    assert extractor.extract("Microsoft SQL Server") == {
        "SQL",
        "Microsoft SQL Server"
    }


# Test that cloud platforms and individual services are extracted.
def test_vocabulary_cloud_services(extractor):
    description = "Experience with AWS Lambda and Amazon S3."

    assert extractor.extract(description) == {
        "AWS",
        "AWS Lambda",
        "AWS S3"
    }


# Test that multi-word skills can be extracted.
def test_vocabulary_multi_word_skills(extractor):
    description = (
        "Experience with Spring Boot, "
        "Tailwind CSS and distributed systems."
    )

    assert extractor.extract(description) == {
        "Spring Boot",
        "Tailwind CSS",
        "CSS",
        "Distributed Systems"
    }


# Test that soft skills can be extracted.
def test_vocabulary_soft_skills(extractor):
    description = (
        "Strong communication skills, "
        "problem-solving abilities and attention to detail."
    )

    assert extractor.extract(description) == {
        "Communication",
        "Problem Solving",
        "Attention to Detail"
    }


# Test that a realistic backend job description produces the expected skills.
def test_vocabulary_backend_description(extractor):
    description = """
        We are looking for a junior backend developer.

        Requirements:
        - Experience with Java and Spring Boot.
        - Familiarity with PostgreSQL and Redis.
        - Experience building RESTful APIs.
        - Knowledge of Docker and Kubernetes.
        - Familiarity with Git and GitHub Actions.
        - Experience with unit testing and integration testing.
        - Strong problem-solving and communication skills.
    """

    expected = {
        "Java",
        "Spring Boot",
        "PostgreSQL",
        "Redis",
        "REST APIs",
        "Docker",
        "Kubernetes",
        "Git",
        "GitHub",
        "GitHub Actions",
        "Unit Testing",
        "Integration Testing",
        "Problem Solving",
        "Communication"
    }

    assert extractor.extract(description) == expected


# Test that a realistic frontend job description produces the expected skills.
def test_vocabulary_frontend_description(extractor):
    description = """
        We are seeking a frontend developer.

        Requirements:
        - Experience with JavaScript and TypeScript.
        - Familiarity with React and Next.js.
        - Knowledge of HTML, CSS and Tailwind CSS.
        - Experience with Redux and Jest.
        - Understanding of responsive design and web accessibility.
        - Experience using Git and Figma.
    """

    expected = {
        "JavaScript",
        "TypeScript",
        "React",
        "Next.js",
        "HTML",
        "CSS",
        "Tailwind CSS",
        "Redux",
        "Jest",
        "Responsive Design",
        "Web Accessibility",
        "Git",
        "Figma"
    }

    assert extractor.extract(description) == expected