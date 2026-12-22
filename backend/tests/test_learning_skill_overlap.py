from app.services.negation_aware_extractor import (
    extract_negation_aware_skills
)


def test_machine_learning_is_not_learning_status():
    result = extract_negation_aware_skills(
        "Machine learning engineer experienced in Python and SQL."
    )

    assert result["present_skills"] == [
        "Machine Learning",
        "Python",
        "SQL"
    ]
    assert result["ambiguous_skills"] == []
    assert result["negated_skills"] == []


def test_machine_learning_followed_by_learning():
    result = extract_negation_aware_skills(
        "Machine learning engineer currently learning Docker."
    )

    assert result["present_skills"] == ["Machine Learning"]
    assert result["ambiguous_skills"] == ["Docker"]


def test_learning_multiple_skills():
    result = extract_negation_aware_skills(
        "I am learning Python and SQL."
    )

    assert result["present_skills"] == []
    assert result["ambiguous_skills"] == ["Python", "SQL"]


def test_machine_learning_with_negated_skill():
    result = extract_negation_aware_skills(
        "I have machine learning experience "
        "but have never used Docker."
    )

    assert result["present_skills"] == ["Machine Learning"]
    assert result["negated_skills"] == ["Docker"]
    assert result["ambiguous_skills"] == []


def test_original_resume_skill_extraction():
    resume = (
        "Machine learning engineer experienced in Python, "
        "pandas, NumPy, sklearn, SQL and FastAPI. "
        "Built models using PyTorch and deployed APIs using Docker."
    )

    result = extract_negation_aware_skills(resume)

    assert set(result["present_skills"]) == {
        "Machine Learning",
        "Python",
        "pandas",
        "NumPy",
        "scikit-learn",
        "SQL",
        "FastAPI",
        "PyTorch",
        "Docker"
    }

    assert result["ambiguous_skills"] == []
    assert result["negated_skills"] == []