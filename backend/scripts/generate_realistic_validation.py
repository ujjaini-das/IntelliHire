
import csv
from pathlib import Path

OUTPUT_PATH = Path("data/realistic_validation_v1.csv")

FIELDS = [
    "id",
    "role",
    "resume_text",
    "job_description",
    "label",
    "label_name",
    "scenario",
    "label_reason"
]

LABEL_NAMES = {
    0: "Weak Match",
    1: "Partial Match",
    2: "Strong Match"
}

ROLES = [
    {
        "role": "Python Backend Developer",
        "job": (
            "We are hiring a Python backend developer with at least "
            "2 years of backend experience. Python, FastAPI and SQL "
            "are required. REST API development is critical. "
            "Docker is preferred."
        ),
        "examples": [
            (
                "Backend developer with 3 years of experience building "
                "REST APIs using Python, FastAPI and SQL. Deployed "
                "services using Docker.",
                2,
                "Relevant experience and all required skills"
            ),
            (
                "Junior developer with 8 months of experience using "
                "Python, FastAPI and SQL to build REST APIs.",
                1,
                "Required skills present but experience is insufficient"
            ),
            (
                "Graphic designer with 4 years of experience in "
                "Figma, branding and visual design. No programming "
                "or backend development experience.",
                0,
                "Unrelated experience and missing critical skills"
            ),
            (
                "Python developer with 3 years of experience in "
                "Python and SQL. Has not worked on REST APIs or "
                "FastAPI.",
                0,
                "Missing critical REST API experience"
            ),
            (
                "Backend engineer with 4 years of experience building "
                "REST APIs with Python and FastAPI. Uses SQL daily. "
                "No Docker experience.",
                2,
                "Only an optional skill is missing"
            ),
            (
                "Developer with 2 years of experience in Python "
                "and REST API development using Flask and SQL. "
                "Has not used FastAPI.",
                1,
                "Relevant experience but missing required framework"
            )
        ]
    },
    {
        "role": "Machine Learning Engineer",
        "job": (
            "Seeking a machine learning engineer with 2 years of "
            "applied ML experience. Python, scikit-learn and model "
            "evaluation are required. Model deployment is critical. "
            "PyTorch is preferred."
        ),
        "examples": [
            (
                "ML engineer with 3 years of experience using Python, "
                "scikit-learn and model evaluation. Deployed models "
                "as production services and used PyTorch.",
                2,
                "Meets critical requirements and experience"
            ),
            (
                "ML intern with 6 months of experience in Python, "
                "scikit-learn and model evaluation. Has deployed "
                "one model during an internship.",
                1,
                "Relevant skills but limited professional experience"
            ),
            (
                "Sales executive with 5 years of experience in "
                "customer acquisition and account management. "
                "No machine learning or programming experience.",
                0,
                "Unrelated professional background"
            ),
            (
                "Data scientist with 2 years of experience in "
                "Python, scikit-learn and model evaluation. "
                "Has never deployed a machine learning model.",
                0,
                "Missing critical model deployment experience"
            ),
            (
                "ML engineer with 3 years of experience in Python, "
                "scikit-learn, model evaluation and model deployment. "
                "No experience with PyTorch.",
                2,
                "Meets all mandatory requirements"
            ),
            (
                "Research assistant with 1 year of experience in "
                "Python, scikit-learn, model evaluation and "
                "deploying small ML models.",
                1,
                "Relevant skills but insufficient experience"
            )
        ]
    },
    {
        "role": "Frontend Developer",
        "job": (
            "Hiring a frontend developer with 2 years of experience. "
            "JavaScript, React and CSS are required. Building "
            "interactive web interfaces is critical. TypeScript "
            "is preferred."
        ),
        "examples": [
            (
                "Frontend developer with 3 years of experience "
                "building interactive web interfaces using "
                "JavaScript, React, CSS and TypeScript.",
                2,
                "Meets all required and preferred skills"
            ),
            (
                "Frontend intern with 9 months of experience "
                "building interactive interfaces with JavaScript, "
                "React and CSS.",
                1,
                "Insufficient professional experience"
            ),
            (
                "Mechanical engineer with 4 years of experience "
                "in CAD and manufacturing. No web development "
                "or JavaScript experience.",
                0,
                "Unrelated experience and no critical skills"
            ),
            (
                "Frontend engineer with 3 years of experience "
                "using JavaScript, React and CSS to build "
                "interactive web interfaces. No TypeScript.",
                2,
                "Only a preferred skill is missing"
            ),
            (
                "Web developer with 2 years of experience "
                "building interactive interfaces with JavaScript "
                "and CSS using Vue. No React experience.",
                1,
                "Relevant experience but missing required React"
            ),
            (
                "Graphic designer with 3 years of experience "
                "using Figma and Photoshop. Designs static "
                "website mockups but has never implemented "
                "interactive web interfaces.",
                0,
                "Missing critical implementation experience"
            )
        ]
    },
    {
        "role": "Data Analyst",
        "job": (
            "We need a data analyst with at least 1 year of "
            "experience. SQL, Excel and data visualization are "
            "required. Experience analyzing business data is "
            "critical. Python is preferred."
        ),
        "examples": [
            (
                "Data analyst with 2 years of experience analyzing "
                "business data using SQL, Excel and data visualization. "
                "Also uses Python for reporting.",
                2,
                "Meets all mandatory requirements"
            ),
            (
                "Data analyst intern with 6 months of experience "
                "analyzing business data using SQL, Excel and "
                "data visualization.",
                1,
                "Relevant experience below the minimum"
            ),
            (
                "Customer support specialist with 3 years of "
                "experience resolving customer complaints. "
                "No SQL or business data analysis experience.",
                0,
                "Unrelated background and missing critical skills"
            ),
            (
                "Business analyst with 2 years of experience "
                "analyzing business data using SQL, Excel and "
                "data visualization. No Python experience.",
                2,
                "Optional Python skill is missing"
            ),
            (
                "Data analyst with 2 years of experience in "
                "business data analysis, Excel and visualization. "
                "Has not used SQL.",
                1,
                "Missing a required technical skill"
            ),
            (
                "Python developer with 2 years of experience "
                "building web APIs. Uses SQL but has no "
                "business data analysis experience.",
                0,
                "Missing critical business analysis experience"
            )
        ]
    }
]


def main():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    rows = []

    for role_index, role in enumerate(ROLES, start=1):
        for example_index, example in enumerate(
            role["examples"], start=1
        ):
            resume, label, reason = example

            rows.append({
                "id": f"RV1-{role_index:02d}-{example_index:02d}",
                "role": role["role"],
                "resume_text": resume,
                "job_description": role["job"],
                "label": label,
                "label_name": LABEL_NAMES[label],
                "scenario": reason,
                "label_reason": reason
            })

    with OUTPUT_PATH.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Dataset saved to: {OUTPUT_PATH}")
    print(f"Total examples: {len(rows)}")
    print(f"Roles: {len(ROLES)}")

    for label, name in LABEL_NAMES.items():
        count = sum(row["label"] == label for row in rows)
        print(f"{name}: {count}")


if __name__ == "__main__":
    main()
