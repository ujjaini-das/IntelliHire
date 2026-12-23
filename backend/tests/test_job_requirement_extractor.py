
import pytest

from app.services.job_requirement_extractor import (
    extract_job_requirements,
)


@pytest.mark.parametrize(
    "description,required,preferred,critical,years",
    [
        (
            "We are hiring a Python backend developer with at least "
            "2 years of backend experience. Python, FastAPI and SQL "
            "are required. REST API development is critical. "
            "Docker is preferred.",
            ["FastAPI", "Python", "REST API", "SQL"],
            ["Docker"],
            ["REST API"],
            2.0,
        ),
        (
            "Seeking a machine learning engineer with 2 years of "
            "applied ML experience. Python, scikit-learn and model "
            "evaluation are required. Model deployment is critical. "
            "PyTorch is preferred.",
            [
                "Machine Learning",
                "Model Deployment",
                "Model Evaluation",
                "Python",
                "scikit-learn",
            ],
            ["PyTorch"],
            ["Model Deployment"],
            2.0,
        ),
        (
            "Hiring a frontend developer with 2 years of experience. "
            "JavaScript, React and CSS are required. Building "
            "interactive web interfaces is critical. "
            "TypeScript is preferred.",
            [
                "CSS",
                "JavaScript",
                "React",
                "Web Interface Implementation",
            ],
            ["TypeScript"],
            ["Web Interface Implementation"],
            2.0,
        ),
        (
            "We need a data analyst with at least 1 year of experience. "
            "SQL, Excel and data visualization are required. "
            "Experience analyzing business data is critical. "
            "Python is preferred.",
            ["Business Analysis", "Excel", "SQL"],
            ["Python"],
            ["Business Analysis"],
            1.0,
        ),
    ],
)
def test_extract_job_requirements(
    description,
    required,
    preferred,
    critical,
    years,
):
    result = extract_job_requirements(description)

    assert result["required_skills"] == required
    assert result["preferred_skills"] == preferred
    assert result["critical_skills"] == critical
    assert result["min_experience_years"] == years


def test_required_skill_wins_if_also_preferred():
    result = extract_job_requirements(
        "Python is preferred. Python and SQL are required."
    )

    assert result["required_skills"] == ["Python", "SQL"]
    assert result["preferred_skills"] == []


def test_unmarked_skills_default_to_required():
    result = extract_job_requirements(
        "We need a developer with Python, SQL and FastAPI."
    )

    assert result["required_skills"] == [
        "FastAPI",
        "Python",
        "SQL",
    ]
    assert result["preferred_skills"] == []


def test_empty_description():
    result = extract_job_requirements("")

    assert result["required_skills"] == []
    assert result["preferred_skills"] == []
    assert result["critical_requirements"] == []
    assert result["min_experience_years"] == 0.0


def test_preferred_skills_are_not_required():
    result = extract_job_requirements(
        "Python and SQL are required. Docker is a nice to have."
    )

    assert result["required_skills"] == ["Python", "SQL"]
    assert result["preferred_skills"] == ["Docker"]
    assert result["all_skills"] == ["Docker", "Python", "SQL"]


def test_preferred_experience_does_not_increase_minimum():
    result = extract_job_requirements(
        "At least 2 years of professional experience required. "
        "5 years of experience is preferred."
    )

    assert result["min_experience_years"] == 2.0


def test_preferred_experience_only():
    result = extract_job_requirements(
        "5 years of professional experience is preferred."
    )

    assert result["min_experience_years"] == 0.0


def test_required_experience_with_comma_separated_preference():
    result = extract_job_requirements(
        "At least 2 years of experience, 5 years preferred."
    )

    assert result["min_experience_years"] == 2.0
