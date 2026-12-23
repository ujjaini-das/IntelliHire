
from app.services.experience_features import (
    extract_experience_duration,
    extract_experience_features,
)
from app.services.hybrid_matcher import calculate_hybrid_match


def test_internship_is_not_professional_experience():
    result = extract_experience_duration(
        "Completed a 6-month software development internship."
    )

    assert result["professional_experience_years"] == 0.0
    assert result["internship_experience_years"] == 0.5


def test_professional_experience_is_detected():
    result = extract_experience_duration(
        "I have 1 year of professional work experience."
    )

    assert result["professional_experience_years"] == 1.0
    assert result["internship_experience_years"] == 0.0


def test_internship_does_not_satisfy_professional_requirement():
    features = extract_experience_features(
        "Completed a 6-month software development internship.",
        "At least 1 year of professional work experience required.",
    )

    assert features["experience_years_required"] == 1.0
    assert features["resume_experience_years"] == 0.0
    assert features["experience_years_gap"] == 1.0


def test_professional_and_internship_durations_are_separate():
    result = extract_experience_duration(
        "Worked as a developer for 1 year of professional experience. "
        "Completed a 6-month internship."
    )

    assert result["professional_experience_years"] == 1.0
    assert result["internship_experience_years"] == 0.5


def test_unclassified_duration_is_not_professional():
    result = extract_experience_duration(
        "Worked on a project for 2 years."
    )

    assert result["professional_experience_years"] == 0.0
    assert result["other_experience_years"] == 2.0


def test_preferred_skills_are_not_counted_as_required():
    result = calculate_hybrid_match(
        "Python and MongoDB experience.",
        "Python and MongoDB are required. Git is preferred.",
    )

    assert result["skill_gap"]["required_count"] == 2
    assert "Git" in result["preferred_skill_gap"]["missing_skills"]
    assert "Git" not in result["skill_gap"]["missing_skills"]
