import re

from app.services.skills import SKILLS


def extract_skills(text: str) -> list[str]:
    if not text or not text.strip():
        return []

    found_skills = []

    for skill, aliases in SKILLS.items():
        for alias in aliases:
            pattern = rf"(?<![\w+#]){re.escape(alias)}(?![\w+#])"

            if re.search(pattern, text, re.IGNORECASE):
                found_skills.append(skill)
                break

    return sorted(found_skills)