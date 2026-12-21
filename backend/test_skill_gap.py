from app.services.skill_gap import calculate_skill_gap

candidate_skills = [
    "Python",
    "SQL",
    "Git",
    "Java",
    "React"
]

required_skills = [
    "Python",
    "FastAPI",
    "SQL",
    "Docker",
    "Git"
]

result = calculate_skill_gap(
    candidate_skills,
    required_skills
)

print(result)