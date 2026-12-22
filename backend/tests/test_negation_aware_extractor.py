
from app.services.negation_aware_extractor import (
    extract_negation_aware_skills
)


def test_positive_skills():
    result = extract_negation_aware_skills(
        "I have experience with Python and SQL."
    )

    assert result["present_skills"] == ["Python", "SQL"]
    assert result["negated_skills"] == []
    assert result["ambiguous_skills"] == []


def test_single_negated_skill():
    result = extract_negation_aware_skills(
        "I have no experience with FastAPI."
    )

    assert result["present_skills"] == []
    assert result["negated_skills"] == ["FastAPI"]


def test_multiple_negated_skills():
    result = extract_negation_aware_skills(
        "I have no experience with Java or React."
    )

    assert result["present_skills"] == []
    assert result["negated_skills"] == ["Java", "React"]


def test_positive_and_negative_sentences():
    result = extract_negation_aware_skills(
        "I use Python and SQL. "
        "I have never used Docker."
    )

    assert result["present_skills"] == ["Python", "SQL"]
    assert result["negated_skills"] == ["Docker"]


def test_contrast_between_clauses():
    result = extract_negation_aware_skills(
        "I know Python but have not used Docker."
    )

    assert result["present_skills"] == ["Python"]
    assert result["negated_skills"] == ["Docker"]


def test_not_only_is_positive():
    result = extract_negation_aware_skills(
        "I use not only Python but also SQL."
    )

    assert result["present_skills"] == ["Python", "SQL"]
    assert result["negated_skills"] == []


def test_conflicting_skill_mentions():
    result = extract_negation_aware_skills(
        "I have experience with FastAPI. "
        "I have no experience with FastAPI."
    )

    assert result["present_skills"] == []
    assert result["negated_skills"] == []
    assert result["ambiguous_skills"] == ["FastAPI"]


def test_learning_is_not_confirmed_experience():
    result = extract_negation_aware_skills(
        "I am learning Docker."
    )

    assert result["present_skills"] == []
    assert result["ambiguous_skills"] == ["Docker"]


def test_skill_aliases():
    result = extract_negation_aware_skills(
        "I use sklearn and postgres."
    )

    assert result["present_skills"] == [
        "PostgreSQL",
        "scikit-learn"
    ]


def test_empty_input():
    result = extract_negation_aware_skills("")

    assert result == {
        "present_skills": [],
        "negated_skills": [],
        "ambiguous_skills": []
    }


def test_no_rest_api_or_fastapi_experience():
    result = extract_negation_aware_skills(
        "Has not worked on REST APIs or FastAPI."
    )

    assert result["present_skills"] == []
    assert result["negated_skills"] == [
        "FastAPI",
        "REST API"
    ]


def test_negative_contraction():
    result = extract_negation_aware_skills(
        "I haven't used Kubernetes."
    )

    assert result["present_skills"] == []
    assert result["negated_skills"] == ["Kubernetes"]
