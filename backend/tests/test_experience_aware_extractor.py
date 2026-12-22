import pytest

from app.services.experience_aware_extractor import (
    EXPERIENCE_WEIGHTS,
    extract_experience_aware_skills,
)


@pytest.mark.parametrize(
    "resume,skill,expected_level,expected_weight",
    [
        (
            "Python, SQL and Docker.",
            "Python",
            "mentioned",
            0.4,
        ),
        (
            "Currently learning Python.",
            "Python",
            "learning",
            0.2,
        ),
        (
            "Built a project using Python.",
            "Python",
            "project",
            0.7,
        ),
        (
            "Completed an internship using Python.",
            "Python",
            "internship",
            0.85,
        ),
        (
            "Professional experience with Python.",
            "Python",
            "professional",
            1.0,
        ),
        (
            "No experience with Python.",
            "Python",
            "negated",
            0.0,
        ),
    ],
)
def test_experience_levels(
    resume,
    skill,
    expected_level,
    expected_weight,
):
    result = extract_experience_aware_skills(resume)

    assert result[skill]["experience_level"] == expected_level
    assert result[skill]["weight"] == expected_weight
    assert result[skill]["conflicting"] is False


def test_different_experience_levels():
    resume = (
        "Built a project using Python and SQL. "
        "Currently learning Docker. "
        "No experience with Kubernetes."
    )

    result = extract_experience_aware_skills(resume)

    assert result["Python"]["experience_level"] == "project"
    assert result["SQL"]["experience_level"] == "project"
    assert result["Docker"]["experience_level"] == "learning"
    assert result["Kubernetes"]["experience_level"] == "negated"


def test_internship_experience_multiple_skills():
    resume = (
        "Completed an internship using Python, "
        "SQL and Docker."
    )

    result = extract_experience_aware_skills(resume)

    for skill in ["Python", "SQL", "Docker"]:
        assert result[skill]["experience_level"] == "internship"


def test_machine_learning_is_not_learning_status():
    result = extract_experience_aware_skills(
        "Machine learning engineer with Python skills."
    )

    assert result["Machine Learning"]["experience_level"] == "mentioned"
    assert result["Python"]["experience_level"] == "mentioned"


def test_conflicting_evidence():
    resume = (
        "Built a project using Python. "
        "No experience with Python."
    )

    result = extract_experience_aware_skills(resume)

    assert result["Python"]["experience_level"] == "ambiguous"
    assert result["Python"]["weight"] is None
    assert result["Python"]["conflicting"] is True


def test_stronger_positive_evidence():
    resume = (
        "Python, SQL. "
        "Built a project using Python."
    )

    result = extract_experience_aware_skills(resume)

    assert result["Python"]["experience_level"] == "project"
    assert result["Python"]["weight"] == 0.7
    assert result["SQL"]["experience_level"] == "mentioned"


def test_learning_scope_reset():
    resume = (
        "Built a project using Python "
        "and currently learning Docker."
    )

    result = extract_experience_aware_skills(resume)

    assert result["Python"]["experience_level"] == "project"
    assert result["Docker"]["experience_level"] == "learning"


def test_negated_skill_does_not_receive_positive_weight():
    resume = (
        "No experience with Python or SQL. "
        "Built a project using Docker."
    )

    result = extract_experience_aware_skills(resume)

    assert result["Python"]["weight"] == 0.0
    assert result["SQL"]["weight"] == 0.0
    assert result["Docker"]["weight"] == 0.7


@pytest.mark.parametrize("resume", [None, "", "   ", 123])
def test_invalid_input(resume):
    assert extract_experience_aware_skills(resume) == {}


def test_weight_ordering():
    assert (
        EXPERIENCE_WEIGHTS["negated"]
        < EXPERIENCE_WEIGHTS["learning"]
        < EXPERIENCE_WEIGHTS["mentioned"]
        < EXPERIENCE_WEIGHTS["project"]
        < EXPERIENCE_WEIGHTS["internship"]
        < EXPERIENCE_WEIGHTS["professional"]
    )