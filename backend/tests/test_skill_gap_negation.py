from app.services.skill_gap_analyzer import analyze_skill_gap


def test_confirmed_skills_are_matched():
    result = analyze_skill_gap(
        "I have experience with Python and SQL.",
        "Python and SQL are required."
    )

    assert result["matched_skills"] == ["Python", "SQL"]
    assert result["missing_skills"] == []
    assert result["skill_coverage"] == 100.0


def test_negated_skill_is_not_matched():
    result = analyze_skill_gap(
        "I know Python. I have no experience with Docker.",
        "Python and Docker are required."
    )

    assert result["matched_skills"] == ["Python"]
    assert result["missing_skills"] == ["Docker"]
    assert result["negated_skills"] == ["Docker"]
    assert result["negated_job_skills"] == ["Docker"]
    assert result["skill_coverage"] == 50.0


def test_learning_skill_is_ambiguous():
    result = analyze_skill_gap(
        "I use Python. I am currently learning Kubernetes.",
        "Python and Kubernetes are required."
    )

    assert result["matched_skills"] == ["Python"]
    assert result["missing_skills"] == ["Kubernetes"]
    assert result["ambiguous_skills"] == ["Kubernetes"]
    assert result["ambiguous_job_skills"] == ["Kubernetes"]
    assert result["skill_coverage"] == 50.0


def test_mixed_skill_statuses():
    result = analyze_skill_gap(
        "I have experience with Python and SQL. "
        "I have no experience with Docker. "
        "I am currently learning Kubernetes.",
        "Python, SQL, Docker and Kubernetes are required."
    )

    assert result["matched_skills"] == ["Python", "SQL"]
    assert result["missing_skills"] == ["Docker", "Kubernetes"]
    assert result["negated_job_skills"] == ["Docker"]
    assert result["ambiguous_job_skills"] == ["Kubernetes"]
    assert result["skill_coverage"] == 50.0


def test_conflicting_evidence_is_ambiguous():
    result = analyze_skill_gap(
        "I have experience with FastAPI. "
        "I have no experience with FastAPI.",
        "FastAPI is required."
    )

    assert result["matched_skills"] == []
    assert result["missing_skills"] == ["FastAPI"]
    assert result["ambiguous_skills"] == ["FastAPI"]
    assert result["skill_coverage"] == 0.0


def test_additional_skills_exclude_negated_skills():
    result = analyze_skill_gap(
        "I use Python and SQL. "
        "I have never used Docker.",
        "Python is required."
    )

    assert result["matched_skills"] == ["Python"]
    assert result["additional_skills"] == ["SQL"]
    assert result["negated_skills"] == ["Docker"]
    assert result["negated_job_skills"] == []


def test_no_recognized_job_skills():
    result = analyze_skill_gap(
        "I have experience with Python.",
        ""
    )

    assert result["job_skills"] == []
    assert result["matched_skills"] == []
    assert result["missing_skills"] == []
    assert result["additional_skills"] == ["Python"]
    assert result["skill_coverage"] == 0.0


def test_empty_resume():
    result = analyze_skill_gap(
        "",
        "Python and SQL are required."
    )

    assert result["resume_skills"] == []
    assert result["matched_skills"] == []
    assert result["missing_skills"] == ["Python", "SQL"]
    assert result["skill_coverage"] == 0.0


def test_negated_multiple_required_skills():
    result = analyze_skill_gap(
        "I have no experience with REST API or FastAPI. "
        "I have experience with Python.",
        "Python, REST API and FastAPI are required."
    )

    assert result["matched_skills"] == ["Python"]
    assert result["missing_skills"] == ["FastAPI", "REST API"]
    assert result["negated_job_skills"] == ["FastAPI", "REST API"]
    assert result["skill_coverage"] == 33.33