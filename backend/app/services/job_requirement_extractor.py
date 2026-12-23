
import re

from app.services.skill_extractor import extract_skills


SENTENCE_PATTERN = re.compile(r"(?<=[.!?])\s+|\n+")

PREFERRED_PATTERN = re.compile(
    r"\b(?:preferred|preferably|desirable|optionally|optional|"
    r"nice\s+to\s+have|good\s+to\s+have|bonus|a\s+plus)\b",
    re.IGNORECASE,
)

REQUIRED_PATTERN = re.compile(
    r"\b(?:required|mandatory|must[- ]have|essential|"
    r"are\s+needed|is\s+needed|need\s+to\s+have)\b",
    re.IGNORECASE,
)

CRITICAL_PATTERN = re.compile(
    r"\b(?:critical|crucial|key\s+responsibilit(?:y|ies)|"
    r"core\s+responsibilit(?:y|ies)|must\s+demonstrate)\b",
    re.IGNORECASE,
)

EXPERIENCE_PATTERN = re.compile(
    r"\b(?:at\s+least\s+|minimum\s+of\s+|minimum\s+|"
    r"more\s+than\s+|over\s+)?"
    r"(\d+(?:\.\d+)?)\s*\+?\s*years?\b",
    re.IGNORECASE,
)


def _split_sentences(text):
    return [
        sentence.strip()
        for sentence in SENTENCE_PATTERN.split(text)
        if sentence.strip()
    ]


def _split_experience_clauses(text):
    return [
        clause.strip()
        for clause in re.split(
            r"[.!?;\n]+|,\s*(?=\d+(?:\.\d+)?\s*\+?\s*years?\b)",
            text,
        )
        if clause.strip()
    ]


def _extract_minimum_experience(text):
    required_years = []

    for clause in _split_experience_clauses(text):
        if PREFERRED_PATTERN.search(clause):
            continue

        matches = EXPERIENCE_PATTERN.finditer(clause)

        for match in matches:
            required_years.append(float(match.group(1)))

    return max(required_years) if required_years else 0.0


def extract_job_requirements(job_description):
    if (
        not isinstance(job_description, str)
        or not job_description.strip()
    ):
        return {
            "required_skills": [],
            "preferred_skills": [],
            "critical_skills": [],
            "critical_requirements": [],
            "min_experience_years": 0.0,
            "all_skills": [],
            "skill_categories": {},
        }

    required_skills = set()
    preferred_skills = set()
    critical_skills = set()
    critical_requirements = []

    for sentence in _split_sentences(job_description):
        sentence_skills = set(extract_skills(sentence))

        is_preferred = bool(PREFERRED_PATTERN.search(sentence))
        is_critical = bool(CRITICAL_PATTERN.search(sentence))

        if is_preferred:
            preferred_skills.update(sentence_skills)
        else:
            required_skills.update(sentence_skills)

        if is_critical:
            critical_requirements.append(sentence)
            critical_skills.update(sentence_skills)

    preferred_skills -= required_skills
    critical_skills &= required_skills

    required = sorted(required_skills)
    preferred = sorted(preferred_skills)
    critical = sorted(critical_skills)

    skill_categories = {
        skill: "required"
        for skill in required
    }

    skill_categories.update({
        skill: "preferred"
        for skill in preferred
    })

    return {
        "required_skills": required,
        "preferred_skills": preferred,
        "critical_skills": critical,
        "critical_requirements": critical_requirements,
        "min_experience_years": _extract_minimum_experience(
            job_description
        ),
        "all_skills": sorted(required_skills | preferred_skills),
        "skill_categories": skill_categories,
    }
