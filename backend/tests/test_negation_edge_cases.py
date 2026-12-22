import pytest

from app.services.negation_aware_extractor import (
    extract_negation_aware_skills
)


@pytest.mark.parametrize(
    "text,present,negated,ambiguous",
    [
        (
            "I have experience with Python and SQL. "
            "I have never used Docker or Kubernetes.",
            ["Python", "SQL"],
            ["Docker", "Kubernetes"],
            []
        ),
        (
            "I have no experience with Java or React. "
            "I use Python professionally.",
            ["Python"],
            ["Java", "React"],
            []
        ),
        (
            "I know Python but have not used Docker.",
            ["Python"],
            ["Docker"],
            []
        ),
        (
            "I am currently learning Kubernetes. "
            "I have experience with SQL.",
            ["SQL"],
            [],
            ["Kubernetes"]
        ),
        (
            "I have experience with FastAPI. "
            "I have no experience with FastAPI.",
            [],
            [],
            ["FastAPI"]
        ),
        (
            "I haven't used Kubernetes. "
            "I have used Docker.",
            ["Docker"],
            ["Kubernetes"],
            []
        ),
        (
            "I am not only familiar with Python "
            "but also familiar with SQL.",
            ["Python", "SQL"],
            [],
            []
        ),
        (
            "I have no experience with REST API or FastAPI. "
            "I have experience with Python.",
            ["Python"],
            ["FastAPI", "REST API"],
            []
        ),
        (
            "I am learning Python and SQL.",
            [],
            [],
            ["Python", "SQL"]
        ),
        (
            "I have never used Docker. "
            "I am currently learning Kubernetes. "
            "I use Python and SQL.",
            ["Python", "SQL"],
            ["Docker"],
            ["Kubernetes"]
        ),
        (
            "I have no experience with Python. "
            "I have no experience with SQL.",
            [],
            ["Python", "SQL"],
            []
        ),
        (
            "I have used Python and Docker. "
            "I have never used Docker.",
            ["Python"],
            [],
            ["Docker"]
        )
    ]
)
def test_realistic_negation_cases(
    text, present, negated, ambiguous
):
    result = extract_negation_aware_skills(text)

    assert result["present_skills"] == present
    assert result["negated_skills"] == negated
    assert result["ambiguous_skills"] == ambiguous