from app.services.skill_extractor import extract_skills
from app.services.negation_aware_extractor import (
    extract_negation_aware_skills
)


def analyze_skill_gap(
    resume_text: str,
    job_description: str
) -> dict:
    extraction = extract_negation_aware_skills(resume_text)

    resume_skills = set(extraction["present_skills"])
    negated_skills = set(extraction["negated_skills"])
    ambiguous_skills = set(extraction["ambiguous_skills"])

    job_skills = set(extract_skills(job_description))

    matched_skills = resume_skills & job_skills
    missing_skills = job_skills - resume_skills
    additional_skills = resume_skills - job_skills

    ambiguous_job_skills = ambiguous_skills & job_skills
    negated_job_skills = negated_skills & job_skills

    coverage = (
        len(matched_skills) / len(job_skills) * 100
        if job_skills
        else 0.0
    )

    return {
        "resume_skills": sorted(resume_skills),
        "job_skills": sorted(job_skills),
        "matched_skills": sorted(matched_skills),
        "missing_skills": sorted(missing_skills),
        "additional_skills": sorted(additional_skills),
        "skill_coverage": round(coverage, 2),
        "negated_skills": sorted(negated_skills),
        "ambiguous_skills": sorted(ambiguous_skills),
        "negated_job_skills": sorted(negated_job_skills),
        "ambiguous_job_skills": sorted(ambiguous_job_skills)
    }