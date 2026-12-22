import pytest

from app.services.experience_weighted_matcher import (
    calculate_weighted_skill_match,
)


def test_project_learning_and_negated_skills():
    resume = (
        "Built a project using Python. "
        "Currently learning SQL. "
        "No experience with Docker."
    )

    result = calculate_weighted_skill_match(
        resume,
        "Python, SQL and Docker required.",
    )

    assert result["weighted_coverage"] == 0.3
    assert result["required_skill_count"] == 3
    assert result["matched_skills"] == ["Python", "SQL"]
    assert result["learning_skills"] == ["SQL"]
    assert result["negated_skills"] == ["Docker"]
    assert result["missing_skills"] == []


def test_professional_experience_full_coverage():
    resume = "Professional experience with Python and SQL."

    result = calculate_weighted_skill_match(
        resume,
        "Python and SQL",
    )

    assert result["weighted_coverage"] == 1.0
    assert result["matched_skills"] == ["Python", "SQL"]


def test_missing_skills():
    result = calculate_weighted_skill_match(
        "Built a project using Python.",
        "Python and Docker",
    )

    assert result["weighted_coverage"] == 0.35
    assert result["missing_skills"] == ["Docker"]
    assert result["matched_skills"] == ["Python"]


def test_no_matching_skills():
    result = calculate_weighted_skill_match(
        "Python and SQL",
        "Docker and Kubernetes",
    )

    assert result["weighted_coverage"] == 0.0
    assert result["matched_skills"] == []
    assert result["missing_skills"] == ["Docker", "Kubernetes"]


def test_conflicting_evidence():
    resume = (
        "Built a project using Python. "
        "No experience with Python."
    )

    result = calculate_weighted_skill_match(
        resume,
        "Python",
    )

    assert result["weighted_coverage"] == 0.0
    assert result["conflicting_skills"] == ["Python"]
    assert result["matched_skills"] == []
    assert result["skill_details"]["Python"]["weight"] == 0.0


def test_duplicate_job_skills():
    result = calculate_weighted_skill_match(
        "Built a project using Python.",
        "Python, Python, Python",
    )

    assert result["required_skill_count"] == 1
    assert result["weighted_coverage"] == 0.7


def test_extra_resume_skills_do_not_increase_score():
    result = calculate_weighted_skill_match(
        "Python, SQL, Docker and Kubernetes",
        "Python",
    )

    assert result["required_skill_count"] == 1
    assert result["weighted_coverage"] == 0.4
    assert list(result["skill_details"]) == ["Python"]


def test_empty_resume():
    result = calculate_weighted_skill_match(
        "",
        "Python and SQL",
    )

    assert result["weighted_coverage"] == 0.0
    assert result["missing_skills"] == ["Python", "SQL"]


@pytest.mark.parametrize("job", ["", "   ", None, 123])
def test_empty_or_invalid_job_description(job):
    result = calculate_weighted_skill_match(
        "Python and SQL",
        job,
    )

    assert result["weighted_coverage"] == 0.0
    assert result["required_skill_count"] == 0
    assert result["required_skills"] == []
    assert result["skill_details"] == {}


def test_multiline_project_experience():
    resume = (
        "Built a recommendation system using Python, pandas,\n"
        "NumPy and scikit-learn."
    )

    result = calculate_weighted_skill_match(
        resume,
        "Python, pandas, NumPy and scikit-learn",
    )

    assert result["weighted_coverage"] == 0.7
    assert result["required_skill_count"] == 4


def test_internship_weight():
    result = calculate_weighted_skill_match(
        "Completed an internship using Python and Docker.",
        "Python and Docker",
    )

    assert result["weighted_coverage"] == 0.85


def test_all_required_skills_negated():
    result = calculate_weighted_skill_match(
        "No experience with Python or SQL.",
        "Python and SQL",
    )

    assert result["weighted_coverage"] == 0.0
    assert result["negated_skills"] == ["Python", "SQL"]
    assert result["matched_skills"] == []


def test_alias_matching():
    result = calculate_weighted_skill_match(
        "Built a project using sklearn.",
        "scikit-learn",
    )

    assert result["weighted_coverage"] == 0.7
    assert result["matched_skills"] == ["scikit-learn"]


def test_score_is_bounded():
    result = calculate_weighted_skill_match(
        "Professional experience with Python, SQL and Docker.",
        "Python, SQL and Docker",
    )

    assert 0.0 <= result["weighted_coverage"] <= 1.0