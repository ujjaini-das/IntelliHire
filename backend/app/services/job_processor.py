
from app.services.job_requirement_extractor import (
    extract_job_requirements,
)
from app.services.text_processor import preprocess_text


def process_job_description(description: str) -> dict:
    cleaned_text = preprocess_text(description)
    requirements = extract_job_requirements(cleaned_text)

    all_skills = requirements["all_skills"]

    return {
        "description": cleaned_text,
        "character_count": len(cleaned_text),
        "word_count": len(cleaned_text.split()),
        "required_skills": requirements["required_skills"],
        "preferred_skills": requirements["preferred_skills"],
        "critical_skills": requirements["critical_skills"],
        "critical_requirements": requirements[
            "critical_requirements"
        ],
        "min_experience_years": requirements[
            "min_experience_years"
        ],
        "all_skills": all_skills,
        "skill_categories": requirements["skill_categories"],
        "skill_count": len(all_skills),
    }
