
import pytest

from app.services.experience_features import (
    EXPERIENCE_FEATURES,
    extract_experience_features,
)


def test_expected_feature_values():
    resume = """
    I built a project using Python.
    I completed an internship where I used SQL.
    I am currently learning Docker.
    I have no experience with Kubernetes.
    """

    job = """
    Required skills: Python, SQL, Docker,
    Kubernetes and AWS.
    """

    features = extract_experience_features(resume, job)

    assert features["weighted_skill_coverage"] == 0.35
    assert features["negated_skill_count"] == 1
    assert features["learning_skill_count"] == 1
    assert features["conflicting_skill_count"] == 0
    assert features["experience_gap"] == 0.25


def test_empty_inputs():
    features = extract_experience_features("", "")

    assert all(value == 0 for value in features.values())


def test_missing_skills():
    features = extract_experience_features(
        "I built a Python project.",
        "AWS and Docker are required.",
    )

    assert features["weighted_skill_coverage"] == 0
    assert features["experience_gap"] == 0


def test_professional_experience():
    features = extract_experience_features(
        "I have professional experience with Python.",
        "Python is required.",
    )

    assert features["weighted_skill_coverage"] == 1
    assert features["experience_gap"] == 0


def test_negated_experience():
    features = extract_experience_features(
        "I have no experience with Python.",
        "Python is required.",
    )

    assert features["weighted_skill_coverage"] == 0
    assert features["negated_skill_count"] == 1


def test_conflicting_evidence():
    features = extract_experience_features(
        "I know Python. I have no experience with Python.",
        "Python is required.",
    )

    assert features["conflicting_skill_count"] == 1
    assert features["weighted_skill_coverage"] == 0


def test_feature_names():
    features = extract_experience_features(
        "I know Python.",
        "Python is required.",
    )

    assert list(features.keys()) == EXPERIENCE_FEATURES


@pytest.mark.parametrize(
    "resume, job",
    [
        ("", "Python"),
        ("Python", ""),
        (None, None),
        ("I know Python.", "Python and SQL"),
        ("I am learning Docker.", "Docker"),
    ],
)
def test_feature_ranges(resume, job):
    features = extract_experience_features(resume, job)

    assert 0 <= features["weighted_skill_coverage"] <= 1
    assert 0 <= features["experience_gap"] <= 1
    assert features["negated_skill_count"] >= 0
    assert features["learning_skill_count"] >= 0
    assert features["conflicting_skill_count"] >= 0
