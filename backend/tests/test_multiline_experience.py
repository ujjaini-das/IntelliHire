from app.services.experience_aware_extractor import (
    extract_experience_aware_skills,
)


def test_multiline_project_skills():
    resume = (
        "Built a recommendation system using Python, pandas,\n"
        "NumPy and scikit-learn."
    )

    result = extract_experience_aware_skills(resume)

    for skill in ["Python", "pandas", "NumPy", "scikit-learn"]:
        assert result[skill]["experience_level"] == "project"
        assert result[skill]["weight"] == 0.7


def test_multiline_internship_skills():
    resume = (
        "Completed an internship using Python,\r\n"
        "SQL and Docker."
    )

    result = extract_experience_aware_skills(resume)

    for skill in ["Python", "SQL", "Docker"]:
        assert result[skill]["experience_level"] == "internship"


def test_separate_sentences_do_not_share_experience():
    resume = (
        "Built a project using Python.\n"
        "SQL and Docker."
    )

    result = extract_experience_aware_skills(resume)

    assert result["Python"]["experience_level"] == "project"
    assert result["SQL"]["experience_level"] == "mentioned"
    assert result["Docker"]["experience_level"] == "mentioned"


def test_separate_learning_and_project_sections():
    resume = (
        "Built a project using Python.\n\n"
        "Currently learning Docker and Kubernetes."
    )

    result = extract_experience_aware_skills(resume)

    assert result["Python"]["experience_level"] == "project"
    assert result["Docker"]["experience_level"] == "learning"
    assert result["Kubernetes"]["experience_level"] == "learning"


def test_multiline_negation():
    resume = (
        "No experience with Python,\n"
        "SQL or Docker."
    )

    result = extract_experience_aware_skills(resume)

    for skill in ["Python", "SQL", "Docker"]:
        assert result[skill]["experience_level"] == "negated"
        assert result[skill]["weight"] == 0.0