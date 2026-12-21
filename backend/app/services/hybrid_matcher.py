from app.services.tfidf_matcher import calculate_tfidf_similarity
from app.services.semantic_matcher import calculate_semantic_similarity
from app.services.skill_extractor import extract_skills
from app.services.skill_gap import calculate_skill_gap


def calculate_hybrid_match(
    resume_text: str,
    job_description: str
) -> dict:
    if not resume_text.strip() or not job_description.strip():
        raise ValueError("Resume and job description cannot be empty")

    candidate_skills = extract_skills(resume_text)
    required_skills = extract_skills(job_description)

    if not required_skills:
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

    gap = calculate_skill_gap(
        candidate_skills,
        required_skills
    )

    semantic_percentage = max(
        0.0,
        min(100.0, semantic["semantic_percentage"])
    )

    tfidf_percentage = tfidf["similarity_percentage"]
    skill_percentage = gap["match_percentage"]

    hybrid_percentage = round(
        0.5 * semantic_percentage
        + 0.2 * tfidf_percentage
        + 0.3 * skill_percentage,
        2
    )

    suggestions = [
        f"Consider learning {skill} or highlighting relevant experience if you have it."
        for skill in gap["missing_skills"]
    ]

    return {
        "hybrid_percentage": hybrid_percentage,
        "semantic_percentage": semantic_percentage,
        "tfidf_percentage": tfidf_percentage,
        "skill_percentage": skill_percentage,
        "candidate_skills": candidate_skills,
        "required_skills": required_skills,
        "skill_gap": gap,
        "suggestions": suggestions
    }