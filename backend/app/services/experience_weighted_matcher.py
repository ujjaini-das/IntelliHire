
from app.services.experience_aware_extractor import (
    extract_experience_aware_skills,
)
from app.services.skill_extractor import extract_skills


def calculate_weighted_skill_match(
    resume_text,
    job_description,
    required_skills=None,
):
    if required_skills is None:
        skills = (
            extract_skills(job_description)
            if isinstance(job_description, str)
            else []
        )
    else:
        skills = sorted(set(required_skills))

    experience = extract_experience_aware_skills(
        resume_text if isinstance(resume_text, str) else ""
    )

    matched_skills = []
    missing_skills = []
    negated_skills = []
    learning_skills = []
    conflicting_skills = []
    skill_details = {}

    total_weight = 0.0

    for skill in skills:
        evidence = experience.get(skill)

        if evidence is None:
            missing_skills.append(skill)
            skill_details[skill] = {
                "experience_level": "missing",
                "weight": 0.0,
            }
            continue

        level = evidence["experience_level"]

        if evidence["conflicting"]:
            conflicting_skills.append(skill)
            weight = 0.0
        elif level == "negated":
            negated_skills.append(skill)
            weight = 0.0
        else:
            weight = evidence["weight"]
            matched_skills.append(skill)

            if level == "learning":
                learning_skills.append(skill)

        total_weight += weight

        skill_details[skill] = {
            "experience_level": level,
            "weight": weight,
        }

    required_count = len(skills)

    weighted_coverage = (
        total_weight / required_count
        if required_count
        else 0.0
    )

    return {
        "required_skills": skills,
        "required_skill_count": required_count,
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "negated_skills": negated_skills,
        "learning_skills": learning_skills,
        "conflicting_skills": conflicting_skills,
        "weighted_coverage": round(weighted_coverage, 4),
        "skill_details": skill_details,
    }
