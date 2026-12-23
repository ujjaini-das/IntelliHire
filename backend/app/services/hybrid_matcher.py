
from app.services.tfidf_matcher import calculate_tfidf_similarity
from app.services.semantic_matcher import calculate_semantic_similarity
from app.services.skill_extractor import extract_skills
from app.services.skill_gap import calculate_skill_gap
from app.services.job_requirement_extractor import extract_job_requirements
from app.services.experience_features import (
    extract_experience_features,
    extract_experience_duration,
)
from app.services.experience_weighted_matcher import calculate_weighted_skill_match


def calculate_hybrid_match(
    resume_text: str,
    job_description: str
) -> dict:
    if not resume_text.strip() or not job_description.strip():
        raise ValueError("Resume and job description cannot be empty")

    candidate_skills = extract_skills(resume_text)
    requirements = extract_job_requirements(job_description)

    required_skills = requirements["required_skills"]
    preferred_skills = requirements["preferred_skills"]
    all_skills = requirements["all_skills"]

    if not all_skills:
        raise ValueError(
            "No recognized technical skills found in job description"
        )

    tfidf = calculate_tfidf_similarity(
        resume_text,
        job_description
    )

    semantic = calculate_semantic_similarity(
        resume_text,
        job_description
    )

    required_gap = calculate_skill_gap(
        candidate_skills,
        required_skills
    )

    preferred_gap = calculate_skill_gap(
        candidate_skills,
        preferred_skills
    )

    semantic_percentage = max(
        0.0,
        min(100.0, semantic["semantic_percentage"])
    )

    tfidf_percentage = tfidf["similarity_percentage"]
    skill_percentage = required_gap["match_percentage"]

    hybrid_percentage = round(
        0.5 * semantic_percentage
        + 0.2 * tfidf_percentage
        + 0.3 * skill_percentage,
        2
    )

    experience_features = extract_experience_features(
        resume_text,
        job_description
    )

    duration_analysis = extract_experience_duration(
        resume_text
    )

    required_experience = calculate_weighted_skill_match(
        resume_text,
        job_description,
        required_skills=required_skills
    )

    preferred_experience = calculate_weighted_skill_match(
        resume_text,
        job_description,
        required_skills=preferred_skills
    )

    suggestions = [
        f"Consider learning {skill} or highlighting relevant experience if you have it."
        for skill in required_gap["missing_skills"]
    ]

    return {
        "hybrid_percentage": hybrid_percentage,
        "semantic_percentage": semantic_percentage,
        "tfidf_percentage": tfidf_percentage,
        "skill_percentage": skill_percentage,
        "candidate_skills": candidate_skills,
        "required_skills": required_skills,
        "preferred_skills": preferred_skills,
        "all_job_skills": all_skills,
        "skill_categories": requirements["skill_categories"],
        "skill_gap": required_gap,
        "preferred_skill_gap": preferred_gap,
        "suggestions": suggestions,
        "experience_features": experience_features,
        "experience_analysis": {
            "required_skill_match": required_experience,
            "preferred_skill_match": preferred_experience,
            "minimum_experience_years": requirements[
                "min_experience_years"
            ],
            "duration_breakdown": duration_analysis,
            "critical_skills": requirements["critical_skills"],
            "critical_requirements": requirements[
                "critical_requirements"
            ]
        }
    }
