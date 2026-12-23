
import re

from app.services.skill_extractor import SKILL_PATTERNS


CLAUSE_SPLIT_PATTERN = re.compile(
    r"(?<=[.!?])\s+|[;]+|(?<![,/&])\r?\n|\b(?:but|however|whereas|although|yet)\b",
    re.IGNORECASE
)

NEGATION_PREFIX_PATTERN = re.compile(
    r"\b(?:"
    r"no\s+(?:(?:prior|professional|practical|hands[- ]on)\s+)?"
    r"(?:experience|knowledge|skills?|familiarity|exposure|expertise)"
    r"|"
    r"not\s+(?:(?:yet|currently|previously|personally|really|ever)\s+)*"
    r"(?:used?|worked|experienced|familiar|knowledgeable|know|knows|"
    r"have|learned|trained|proficient|skilled)"
    r"|"
    r"never\s+(?:(?:previously|personally|really|ever)\s+)*"
    r"(?:used?|worked|learned|studied|trained|developed|deployed)"
    r"|"
    r"(?:haven't|hasn't|hadn't|don't|doesn't|didn't|"
    r"isn't|aren't|wasn't|weren't)\s+"
    r"(?:(?:yet|ever|previously|personally)\s+)*"
    r"(?:used?|worked|learned|studied|trained|developed|"
    r"know|have|been|familiar)"
    r"|"
    r"without\s+(?:(?:any|prior|professional)\s+)*"
    r"(?:experience|knowledge|skills?|exposure)"
    r")\b",
    re.IGNORECASE
)

DIRECT_NEGATION_PREFIX_PATTERN = re.compile(
    r"\b(?:no|without)\s*$",
    re.IGNORECASE
)

DIRECT_NEGATION_SUFFIX_PATTERN = re.compile(
    r"^\s*(?:experience|knowledge|skills?|familiarity|exposure|expertise)\b",
    re.IGNORECASE
)

NEGATION_SUFFIX_PATTERN = re.compile(
    r"^\s*(?::|-|=)?\s*"
    r"(?:(?:is|was)\s+)?"
    r"(?:not\s+(?:used|known|learned|experienced|familiar|"
    r"available|a\s+skill)"
    r"|no\s+experience|none)\b",
    re.IGNORECASE
)

LEARNING_PATTERN = re.compile(
    r"\b(?:"
    r"currently\s+learning|learning|studying|"
    r"plan(?:ning)?\s+to\s+learn|"
    r"want\s+to\s+learn|"
    r"interested\s+in\s+learning|"
    r"beginner\s+(?:in|with|at)|"
    r"limited\s+experience|"
    r"basic\s+knowledge"
    r")\b",
    re.IGNORECASE
)

POSITIVE_RESET_PATTERN = re.compile(
    r"\b(?:"
    r"i\s+(?:have|know|use|used|built|developed|worked|"
    r"implemented|possess|am\s+proficient)"
    r"|"
    r"(?:and|also)\s+(?:have|know|use|used|built|developed|"
    r"implemented|possess)"
    r")\b",
    re.IGNORECASE
)


def normalize_text(text):
    return (
        text.replace("\u2019", "'")
        .replace("\u2018", "'")
        .replace("\u2013", "-")
        .replace("\u2014", "-")
    )


def remove_not_only(text):
    return re.sub(
        r"\bnot\s+only\b",
        "also",
        text,
        flags=re.IGNORECASE
    )


def find_skill_mentions(clause):
    mentions = set()

    for skill, patterns in SKILL_PATTERNS.items():
        for pattern in patterns:
            for match in pattern.finditer(clause):
                mentions.add(
                    (skill, match.start(), match.end())
                )

    return sorted(
        mentions,
        key=lambda item: (item[1], item[2])
    )


def overlaps_skill(match, skill_mentions):
    return any(
        match.start() < end and match.end() > start
        for _, start, end in skill_mentions
    )


def classify_mention(clause, start, end, skill_mentions):
    prefix = clause[:start]
    suffix = clause[end:]

    negative_prefix = NEGATION_PREFIX_PATTERN.search(prefix)

    direct_negative_prefix = (
        DIRECT_NEGATION_PREFIX_PATTERN.search(prefix)
    )

    direct_negative_suffix = (
        DIRECT_NEGATION_SUFFIX_PATTERN.search(suffix)
    )

    negative_suffix = NEGATION_SUFFIX_PATTERN.search(suffix)

    if (
        negative_prefix
        or negative_suffix
        or (
            direct_negative_prefix
            and direct_negative_suffix
        )
    ):
        return "negated"

    learning_matches = [
        match
        for match in LEARNING_PATTERN.finditer(prefix)
        if not overlaps_skill(match, skill_mentions)
    ]

    positive_matches = list(
        POSITIVE_RESET_PATTERN.finditer(prefix)
    )

    last_learning = (
        learning_matches[-1].end()
        if learning_matches else -1
    )

    last_positive = (
        positive_matches[-1].end()
        if positive_matches else -1
    )

    if last_learning > last_positive:
        return "ambiguous"

    return "present"


def extract_negation_aware_skills(text):
    result = {
        "present_skills": [],
        "negated_skills": [],
        "ambiguous_skills": []
    }

    if not isinstance(text, str) or not text.strip():
        return result

    text = normalize_text(text)
    text = remove_not_only(text)

    clauses = CLAUSE_SPLIT_PATTERN.split(text)
    skill_statuses = {}

    for clause in clauses:
        clause = clause.strip()

        if not clause:
            continue

        skill_mentions = find_skill_mentions(clause)

        for skill, start, end in skill_mentions:
            status = classify_mention(
                clause,
                start,
                end,
                skill_mentions
            )

            skill_statuses.setdefault(skill, set()).add(status)

    for skill, statuses in skill_statuses.items():
        if "present" in statuses and "negated" in statuses:
            result["ambiguous_skills"].append(skill)
        elif "negated" in statuses:
            result["negated_skills"].append(skill)
        elif "ambiguous" in statuses:
            result["ambiguous_skills"].append(skill)
        else:
            result["present_skills"].append(skill)

    for key in result:
        result[key].sort()

    return result
