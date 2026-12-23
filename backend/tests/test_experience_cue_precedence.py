
import pytest

from app.services.experience_aware_extractor import (
    extract_experience_aware_skills,
)


@pytest.mark.parametrize(
    "resume,skills,expected",
    [
        (
            "Backend developer with 3 years of experience "
            "building REST APIs using Python, FastAPI and SQL.",
            ["Python", "FastAPI", "SQL", "REST API"],
            "professional",
        ),
        (
            "ML engineer with 3 years of experience "
            "using Python, scikit-learn and model evaluation.",
            ["Python", "scikit-learn", "Model Evaluation"],
            "professional",
        ),
        (
            "Frontend developer with 3 years of experience "
            "building interfaces using JavaScript, React and CSS.",
            ["JavaScript", "React", "CSS"],
            "professional",
        ),
        (
            "Completed an internship building APIs using Python and SQL.",
            ["Python", "SQL"],
            "internship",
        ),
        (
            "Built a personal project using Python and SQL.",
            ["Python", "SQL"],
            "project",
        ),
    ],
)
def test_stronger_context_is_preserved(resume, skills, expected):
    result = extract_experience_aware_skills(resume)

    for skill in skills:
        assert result[skill]["experience_level"] == expected


def test_learning_scope_does_not_override_previous_project():
    result = extract_experience_aware_skills(
        "Built a project using Python and currently learning Docker."
    )

    assert result["Python"]["experience_level"] == "project"
    assert result["Docker"]["experience_level"] == "learning"


def test_professional_context_does_not_override_learning_scope():
    result = extract_experience_aware_skills(
        "3 years of experience using Python, "
        "but currently learning Docker."
    )

    assert result["Python"]["experience_level"] == "professional"
    assert result["Docker"]["experience_level"] == "learning"
