
from app.services.experience_features import (
    EXPERIENCE_FEATURES,
    extract_experience_features,
)


JOB = (
    "We are hiring a Python backend developer with at least "
    "2 years of backend experience. Python, FastAPI and SQL "
    "are required. REST API development is critical. "
    "Docker is preferred."
)


def test_feature_schema_contains_new_features():
    features = extract_experience_features(
        "Backend developer with 3 years of experience. "
        "Professional experience building REST APIs using "
        "Python, FastAPI and SQL.",
        JOB,
    )

    assert set(features) == set(EXPERIENCE_FEATURES)


def test_required_and_preferred_coverage_are_separate():
    features = extract_experience_features(
        "Professional experience building REST APIs using "
        "Python, FastAPI and SQL.",
        JOB,
    )

    assert features["required_skill_coverage"] == 1.0
    assert features["preferred_skill_coverage"] == 0.0


def test_experience_years_gap():
    features = extract_experience_features(
        "Backend developer with 1 year of professional experience.",
        JOB,
    )

    assert features["experience_years_required"] == 2.0
    assert features["resume_experience_years"] == 1.0
    assert features["experience_years_gap"] == 1.0


def test_no_explicit_experience_years():
    features = extract_experience_features(
        "Python developer with FastAPI and SQL experience.",
        JOB,
    )

    assert features["resume_experience_years"] == 0.0
    assert features["experience_years_gap"] == 2.0


def test_empty_job_description():
    features = extract_experience_features(
        "Python developer with 2 years of experience.",
        "",
    )

    assert features["weighted_skill_coverage"] == 0.0
    assert features["required_skill_coverage"] == 0.0
    assert features["preferred_skill_coverage"] == 0.0
    assert features["experience_years_required"] == 0.0
    assert features["critical_requirement_count"] == 0
    assert features["critical_requirement_coverage"] == 0.0
