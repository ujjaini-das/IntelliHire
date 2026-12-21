from app.services.skill_extractor import extract_skills
from app.services.text_processor import preprocess_text


def process_job_description(description: str) -> dict:
    cleaned_text = preprocess_text(description)
    skills = extract_skills(cleaned_text)

    return {
        "description": cleaned_text,
        "character_count": len(cleaned_text),
        "word_count": len(cleaned_text.split()),
        "required_skills": skills,
        "skill_count": len(skills)
    }