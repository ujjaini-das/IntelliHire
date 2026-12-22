from app.services.skill_extractor import extract_skills


def analyze_skill_gap(
    resume_text: str,
    job_description: str
) -> dict:
    resume_skills = set(extract_skills(resume_text))
    job_skills = set(extract_skills(job_description))

    matched_skills = resume_skills & job_skills
    missing_skills = job_skills - resume_skills
    additional_skills = resume_skills - job_skills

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
        "skill_coverage": round(coverage, 2)
    }