def calculate_skill_gap(
    candidate_skills: list[str],
    required_skills: list[str]
) -> dict:
    candidate_map = {
        skill.strip().casefold(): skill.strip()
        for skill in candidate_skills
        if skill.strip()
    }

    required_map = {
        skill.strip().casefold(): skill.strip()
        for skill in required_skills
        if skill.strip()
    }

    matched_skills = sorted(
        required_map[key]
        for key in required_map
        if key in candidate_map
    )

    missing_skills = sorted(
        required_map[key]
        for key in required_map
        if key not in candidate_map
    )

    extra_skills = sorted(
        candidate_map[key]
        for key in candidate_map
        if key not in required_map
    )

    total_required = len(required_map)

    match_percentage = (
        round(len(matched_skills) / total_required * 100, 2)
        if total_required
        else 0.0
    )

    return {
        "matched_skills": matched_skills,
        "missing_skills": missing_skills,
        "extra_skills": extra_skills,
        "matched_count": len(matched_skills),
        "missing_count": len(missing_skills),
        "required_count": total_required,
        "match_percentage": match_percentage
    }