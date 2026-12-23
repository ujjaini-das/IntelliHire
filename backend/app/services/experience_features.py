
import re

from app.services.experience_weighted_matcher import (
    calculate_weighted_skill_match,
)
from app.services.job_requirement_extractor import (
    extract_job_requirements,
)
from app.services.skill_extractor import extract_skills


EXPERIENCE_FEATURES = [
    "weighted_skill_coverage",
    "required_skill_coverage",
    "preferred_skill_coverage",
    "negated_skill_count",
    "learning_skill_count",
    "conflicting_skill_count",
    "skill_evidence_gap",
    "experience_years_required",
    "resume_experience_years",
    "experience_years_gap",
    "critical_requirement_count",
    "critical_requirement_coverage",
]


DURATION_PATTERN = re.compile(
    r"\b(?:(?P<years>\d+(?:\.\d+)?)\s*\+?\s*years?"
    r"(?:\s*(?:and|,)?\s*(?P<extra_months>\d+(?:\.\d+)?)\s*months?)?"
    r"|(?P<months>\d+(?:\.\d+)?)\s*[- ]?months?)\b",
    re.IGNORECASE,
)

INTERNSHIP_PATTERN = re.compile(
    r"\b(?:internship|intern|trainee|industrial training)\b",
    re.IGNORECASE,
)

PROFESSIONAL_PATTERN = re.compile(
    r"\b(?:professional|full[- ]time|employment|employed|"
    r"work experience|worked at|worked for|industry experience|"
    r"backend developer|frontend developer|software developer|"
    r"software engineer|data analyst|data scientist|"
    r"machine learning engineer|business analyst|"
    r"developer|engineer|analyst|consultant|manager)\b",
    re.IGNORECASE,
)

OTHER_PATTERN = re.compile(
    r"\b(?:project|academic|coursework|volunteer|training program|"
    r"student project|personal project|college project)\b",
    re.IGNORECASE,
)


def _get_sentence(text, start, end):
    left = max(
        text.rfind(".", 0, start),
        text.rfind("!", 0, start),
        text.rfind("?", 0, start),
        text.rfind("\n", 0, start),
    ) + 1

    right_candidates = [
        position
        for marker in [".", "!", "?", "\n"]
        if (position := text.find(marker, end)) != -1
    ]

    right = min(right_candidates) if right_candidates else len(text)

    return text[left:right].strip()


def extract_experience_duration(resume_text):
    if not isinstance(resume_text, str):
        resume_text = ""

    durations = {
        "professional_experience_years": 0.0,
        "internship_experience_years": 0.0,
        "other_experience_years": 0.0,
        "unclassified_experience_years": 0.0,
        "detected_periods": [],
    }

    for match in DURATION_PATTERN.finditer(resume_text):
        years = float(match.group("years") or 0)
        extra_months = float(match.group("extra_months") or 0)
        standalone_months = float(match.group("months") or 0)

        duration_years = (
            years + extra_months / 12
            if match.group("years") is not None
            else standalone_months / 12
        )

        sentence = _get_sentence(
            resume_text,
            match.start(),
            match.end(),
        )

        if INTERNSHIP_PATTERN.search(sentence):
            category = "internship_experience_years"
        elif OTHER_PATTERN.search(sentence):
            category = "other_experience_years"
        elif PROFESSIONAL_PATTERN.search(sentence):
            category = "professional_experience_years"
        else:
            category = "unclassified_experience_years"

        durations[category] = max(
            durations[category],
            duration_years,
        )

        durations["detected_periods"].append({
            "text": match.group(0),
            "duration_years": round(duration_years, 2),
            "category": category,
            "context": sentence,
        })

    for key in [
        "professional_experience_years",
        "internship_experience_years",
        "other_experience_years",
        "unclassified_experience_years",
    ]:
        durations[key] = round(durations[key], 2)

    return durations


def _extract_resume_experience_years(resume_text):
    return extract_experience_duration(
        resume_text
    )["professional_experience_years"]


def _calculate_critical_coverage(
    critical_requirements,
    critical_skills,
    skill_details,
):
    if not critical_requirements:
        return 0.0

    critical_skill_set = set(critical_skills)
    requirement_scores = []

    for requirement in critical_requirements:
        requirement_skills = (
            set(extract_skills(requirement))
            & critical_skill_set
        )

        if not requirement_skills:
            requirement_scores.append(0.0)
            continue

        weights = [
            skill_details.get(skill, {}).get("weight", 0.0)
            for skill in requirement_skills
        ]

        requirement_scores.append(
            sum(weights) / len(weights)
        )

    return round(
        sum(requirement_scores) / len(requirement_scores),
        4,
    )


def extract_experience_features(
    resume_text,
    job_description,
):
    resume_text = (
        resume_text
        if isinstance(resume_text, str)
        else ""
    )

    job_description = (
        job_description
        if isinstance(job_description, str)
        else ""
    )

    requirements = extract_job_requirements(
        job_description
    )

    required_skills = requirements["required_skills"]
    preferred_skills = requirements["preferred_skills"]

    required_match = calculate_weighted_skill_match(
        resume_text,
        job_description,
        required_skills=required_skills,
    )

    preferred_match = calculate_weighted_skill_match(
        resume_text,
        job_description,
        required_skills=preferred_skills,
    )

    required_count = required_match["required_skill_count"]
    preferred_count = preferred_match["required_skill_count"]

    required_coverage = (
        len(required_match["matched_skills"]) / required_count
        if required_count
        else 0.0
    )

    preferred_coverage = (
        len(preferred_match["matched_skills"]) / preferred_count
        if preferred_count
        else 0.0
    )

    weighted_coverage = required_match["weighted_coverage"]

    duration = extract_experience_duration(resume_text)

    resume_years = duration["professional_experience_years"]
    required_years = requirements["min_experience_years"]

    experience_years_gap = max(
        0.0,
        required_years - resume_years,
    )

    critical_requirements = requirements[
        "critical_requirements"
    ]

    critical_coverage = _calculate_critical_coverage(
        critical_requirements,
        requirements["critical_skills"],
        required_match["skill_details"],
    )

    return {
        "weighted_skill_coverage": round(
            weighted_coverage,
            4,
        ),
        "required_skill_coverage": round(
            required_coverage,
            4,
        ),
        "preferred_skill_coverage": round(
            preferred_coverage,
            4,
        ),
        "negated_skill_count": len(
            required_match["negated_skills"]
        ),
        "learning_skill_count": len(
            required_match["learning_skills"]
        ),
        "conflicting_skill_count": len(
            required_match["conflicting_skills"]
        ),
        "skill_evidence_gap": round(
            max(0.0, required_coverage - weighted_coverage),
            4,
        ),
        "experience_years_required": round(
            required_years,
            2,
        ),
        "resume_experience_years": round(
            resume_years,
            2,
        ),
        "experience_years_gap": round(
            experience_years_gap,
            2,
        ),
        "critical_requirement_count": len(
            critical_requirements
        ),
        "critical_requirement_coverage": critical_coverage,
    }
