
from app.services.experience_weighted_matcher import (
    calculate_weighted_skill_match,
)


EXPERIENCE_FEATURES = [
    "weighted_skill_coverage",
    "negated_skill_count",
    "learning_skill_count",
    "conflicting_skill_count",
    "experience_gap",
]


def extract_experience_features(
    resume_text,
    job_description,
):
    match = calculate_weighted_skill_match(
        resume_text,
        job_description,
    )

    required_count = match["required_skill_count"]

    unweighted_coverage = (
        len(match["matched_skills"]) / required_count
        if required_count
        else 0.0
    )

    weighted_coverage = match["weighted_coverage"]

    return {
        "weighted_skill_coverage": weighted_coverage,
        "negated_skill_count": len(
            match["negated_skills"]
        ),
        "learning_skill_count": len(
            match["learning_skills"]
        ),
        "conflicting_skill_count": len(
            match["conflicting_skills"]
        ),
        "experience_gap": round(
            max(0.0, unweighted_coverage - weighted_coverage),
            4,
        ),
    }
