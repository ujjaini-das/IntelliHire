from app.services.hybrid_matcher import calculate_hybrid_match


job_description = (
    "We are hiring a backend developer with experience in "
    "Python, SQL, FastAPI and Docker. The developer will "
    "build REST APIs and database-driven applications."
)

resumes = {
    "Strong match": (
        "Backend developer experienced in Python, SQL, "
        "FastAPI and Docker. Built REST APIs and "
        "database-driven applications."
    ),
    "Partial match": (
        "Software developer with experience in Python "
        "and SQL. Built web applications and worked "
        "with relational databases."
    ),
    "Weak match": (
        "Graphic designer with experience in branding, "
        "illustration, typography and visual design."
    )
}


def evaluate():
    scores = {}

    for name, resume in resumes.items():
        result = calculate_hybrid_match(resume, job_description)
        scores[name] = result["hybrid_percentage"]

        print(f"\n{name}")
        print(f"Hybrid score: {result['hybrid_percentage']}%")
        print(f"Semantic score: {result['semantic_percentage']}%")
        print(f"TF-IDF score: {result['tfidf_percentage']}%")
        print(f"Skill score: {result['skill_percentage']}%")
        print(f"Matched skills: {result['skill_gap']['matched_skills']}")
        print(f"Missing skills: {result['skill_gap']['missing_skills']}")

    print("\nRanking")

    for name, score in sorted(
        scores.items(),
        key=lambda item: item[1],
        reverse=True
    ):
        print(f"{name}: {score}%")

    if scores["Strong match"] > scores["Partial match"] > scores["Weak match"]:
        print("\nRanking check: PASSED")
    else:
        print("\nRanking check: NEEDS REVIEW")


if __name__ == "__main__":
    evaluate()