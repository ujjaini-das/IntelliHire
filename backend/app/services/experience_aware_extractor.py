
import re

from app.services.negation_aware_extractor import (
    CLAUSE_SPLIT_PATTERN,
    classify_mention,
    find_skill_mentions,
    normalize_text,
    remove_not_only,
)


EXPERIENCE_WEIGHTS = {
    "negated": 0.0,
    "learning": 0.2,
    "mentioned": 0.4,
    "project": 0.7,
    "internship": 0.85,
    "professional": 1.0,
}


EXPERIENCE_PATTERNS = {
    "learning": re.compile(
        r"\b(?:"
        r"currently\s+learning|learning|studying|"
        r"plan(?:ning)?\s+to\s+learn|"
        r"want\s+to\s+learn|"
        r"interested\s+in\s+learning|"
        r"beginner\s+(?:in|with|at)|"
        r"limited\s+experience|basic\s+knowledge"
        r")\b",
        re.IGNORECASE,
    ),
    "project": re.compile(
        r"\b(?:"
        r"projects?|project[- ]based|"
        r"built|developed|implemented|"
        r"created|deployed|"
        r"building|developing"
        r")\b",
        re.IGNORECASE,
    ),
    "internship": re.compile(
        r"\b(?:"
        r"internships?|intern(?:ed|ing)?|"
        r"internship\s+experience"
        r")\b",
        re.IGNORECASE,
    ),
    "professional": re.compile(
        r"\b(?:"
        r"professional\s+experience|"
        r"industry\s+experience|"
        r"commercial\s+experience|"
        r"professionally|"
        r"production\s+experience|"
        r"worked\s+(?:professionally|full[- ]time)|"
        r"full[- ]time\s+(?:experience|engineer|developer)|"
        r"\d+\+?\s+years?\s+of\s+"
        r"(?:professional|industry|commercial)\s+experience|"
        r"(?:over|more\s+than|approximately|about)\s+"
        r"\d+\+?\s+years?\s+of\s+"
        r"(?:professional|industry|commercial)?\s*experience|"
        r"\d+\+?\s+years?\s+"
        r"(?:of\s+)?(?:hands[- ]on\s+)?experience"
        r")\b",
        re.IGNORECASE,
    ),
}


EXPERIENCE_SCOPE_RESET = re.compile(
    r"\b(?:"
    r"currently|now|previously|"
    r"but|however|whereas|although|"
    r"and\s+(?:i\s+)?(?:am|have|know|use|used|"
    r"built|developed|implemented|worked|"
    r"learn|learning|studying)"
    r")\b",
    re.IGNORECASE,
)


def normalize_resume_layout(text):
    return re.sub(
        r",\s*\n[ \t]*(?=[^\W\d_])",
        ", ",
        text,
    )


def find_experience_cues(clause, skill_mentions):
    cues = []

    for level, pattern in EXPERIENCE_PATTERNS.items():
        for match in pattern.finditer(clause):
            if any(
                match.start() < end and match.end() > start
                for _, start, end in skill_mentions
            ):
                continue

            cues.append(
                (match.start(), match.end(), level)
            )

    return sorted(cues, key=lambda item: (item[1], item[0]))


def get_applicable_cues(clause, start, cues):
    preceding_cues = [
        cue for cue in cues
        if cue[1] <= start
    ]

    if not preceding_cues:
        return []

    resets = list(
        EXPERIENCE_SCOPE_RESET.finditer(
            clause,
            0,
            start,
        )
    )

    if not resets:
        return preceding_cues

    last_reset_end = resets[-1].end()

    return [
        cue for cue in preceding_cues
        if cue[0] >= last_reset_end
    ]


def classify_experience(
    clause,
    start,
    end,
    skill_mentions,
    cues,
):
    status = classify_mention(
        clause,
        start,
        end,
        skill_mentions,
    )

    if status == "negated":
        return "negated"

    applicable_cues = get_applicable_cues(
        clause,
        start,
        cues,
    )

    if not applicable_cues:
        if status == "ambiguous":
            return "learning"

        return "mentioned"

    selected_level = max(
        (cue[2] for cue in applicable_cues),
        key=lambda level: EXPERIENCE_WEIGHTS[level],
    )

    if status == "ambiguous" and selected_level != "learning":
        return "learning"

    return selected_level


def extract_experience_aware_skills(text):
    if not isinstance(text, str) or not text.strip():
        return {}

    text = normalize_text(text)
    text = normalize_resume_layout(text)
    text = remove_not_only(text)

    clauses = CLAUSE_SPLIT_PATTERN.split(text)
    skill_levels = {}

    for clause in clauses:
        clause = clause.strip()

        if not clause:
            continue

        mentions = find_skill_mentions(clause)
        cues = find_experience_cues(clause, mentions)

        for skill, start, end in mentions:
            level = classify_experience(
                clause,
                start,
                end,
                mentions,
                cues,
            )

            skill_levels.setdefault(skill, set()).add(level)

    results = {}

    for skill, levels in sorted(skill_levels.items()):
        positive_levels = levels - {"negated"}

        conflicting = bool(
            "negated" in levels and positive_levels
        )

        if conflicting:
            selected_level = "ambiguous"
            weight = None
        else:
            selected_level = max(
                levels,
                key=lambda level: EXPERIENCE_WEIGHTS[level],
            )
            weight = EXPERIENCE_WEIGHTS[selected_level]

        results[skill] = {
            "experience_level": selected_level,
            "weight": weight,
            "observed_levels": sorted(levels),
            "conflicting": conflicting,
        }

    return results
