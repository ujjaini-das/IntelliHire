import csv
import random
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

roles = [
    ("backend", "Python backend developer",
     ["Python", "FastAPI", "SQL"],
     "Build REST APIs and database services.",
     ["booking platform", "inventory system", "payment service"]),

    ("analytics", "Data analyst",
     ["Python", "SQL", "Power BI"],
     "Analyze business data and build dashboards.",
     ["sales dashboard", "customer analysis", "retail reporting"]),

    ("frontend", "Frontend developer",
     ["React", "JavaScript", "CSS"],
     "Build responsive web interfaces.",
     ["shopping website", "student portal", "travel application"]),

    ("ml", "Machine learning engineer",
     ["Python", "scikit-learn", "model evaluation"],
     "Train and evaluate machine learning models.",
     ["churn prediction", "fraud detection", "demand forecasting"]),

    ("cloud", "Cloud engineer",
     ["Docker", "Kubernetes", "AWS"],
     "Deploy and operate cloud services.",
     ["cloud migration", "container platform", "deployment pipeline"]),

    ("java", "Java developer",
     ["Java", "Spring Boot", "PostgreSQL"],
     "Build backend applications.",
     ["banking application", "library system", "order management"]),

    ("mobile", "Android developer",
     ["Kotlin", "Android", "Firebase"],
     "Develop mobile applications.",
     ["fitness tracker", "food delivery app", "campus navigation app"]),

    ("testing", "QA automation engineer",
     ["Selenium", "Python", "pytest"],
     "Automate software testing.",
     ["checkout testing", "login testing", "regression testing"]),

    ("data", "Data engineer",
     ["Spark", "Python", "Airflow"],
     "Build and maintain data pipelines.",
     ["transaction pipeline", "sensor data pipeline", "analytics pipeline"]),

    ("design", "UI designer",
     ["Figma", "prototyping", "usability testing"],
     "Design and test user interfaces.",
     ["mobile banking interface", "healthcare portal", "e-commerce interface"])
]

unrelated = {
    "backend": [
        "Managed stock inventory for a grocery store.",
        "Prepared social media campaigns for a bakery.",
        "Coordinated hotel reservations.",
        "Organized local music performances."
    ],
    "analytics": [
        "Maintained electrical equipment in a factory.",
        "Designed posters for a theatre company.",
        "Managed hotel reception operations.",
        "Supervised warehouse packing staff."
    ],
    "frontend": [
        "Operated machinery in a textile factory.",
        "Edited promotional videos for a restaurant.",
        "Handled customer billing at a supermarket.",
        "Coordinated catering services."
    ],
    "ml": [
        "Managed retail inventory for a clothing store.",
        "Created advertising content for a fashion brand.",
        "Coordinated travel bookings.",
        "Supervised restaurant kitchen operations."
    ],
    "cloud": [
        "Prepared sales reports for a furniture store.",
        "Photographed products for a jewellery catalogue.",
        "Managed customer accounts for an insurance agency.",
        "Organized community sports events."
    ],
    "java": [
        "Maintained plumbing systems in residential buildings.",
        "Created promotional videos for a travel agency.",
        "Managed cashier operations at a bookstore.",
        "Coordinated wedding catering."
    ],
    "mobile": [
        "Supervised garment production.",
        "Designed printed brochures for a hotel.",
        "Managed reception at a dental clinic.",
        "Coordinated delivery schedules for a florist."
    ],
    "testing": [
        "Maintained agricultural machinery.",
        "Edited audio recordings for a radio station.",
        "Managed customer bookings at a resort.",
        "Supervised inventory at a hardware store."
    ],
    "data": [
        "Managed food preparation in a cafeteria.",
        "Created promotional artwork for a cinema.",
        "Handled ticket sales at a railway station.",
        "Coordinated retail staff shifts."
    ],
    "design": [
        "Repaired industrial pumps at a factory.",
        "Managed wholesale grocery orders.",
        "Handled hotel room bookings.",
        "Supervised delivery operations at a warehouse."
    ]
}


def build_dataset():
    role_ids = [role[0] for role in roles]
    random.Random(42).shuffle(role_ids)

    split_map = {
        role_id: (
            "train" if i < 7
            else "validation" if i < 8
            else "test"
        )
        for i, role_id in enumerate(role_ids)
    }

    rows = []

    for role_id, title, skills, duty, projects in roles:
        a, b, c = skills

        for job_index, project in enumerate(projects, 1):
            job_id = f"{role_id}_{job_index}"

            descriptions = [
                f"Looking for a {title} with {a}, {b} and {c} "
                f"experience. {duty} Project: {project}.",

                f"{title} position for a {project}. "
                f"Responsibilities: {duty} "
                f"Required qualifications include {a}, {b} and {c}.",

                f"We are hiring a {title} to work on a {project}. "
                f"Experience with {a}, {b} and {c} is required. {duty}"
            ]

            description = descriptions[job_index - 1]

            examples = [
                (2, f"Built a {project} using {a}, {b} and {c}."),
                (2, f"Completed a {title} project for a {project} "
                    f"using {a}, {b} and {c}."),
                (2, f"Hands-on experience with {a}, {b} and {c} "
                    f"while developing a {project}."),
                (2, f"Delivered a team project for a {project} "
                    f"using {a}, {b} and {c}."),

                (1, f"Completed a {project} using {a} and {b}."),
                (1, f"Used {a} and {c} in an academic {project}."),
                (1, f"Built a small {project} with {a}."),
                (1, f"Practical experience with {b} and {c} "
                    f"on a {project}.")
            ]

            examples.extend(
                (0, f"{resume} Previous assignment: {project}.")
                for resume in unrelated[role_id]
            )

            for index, (label, resume) in enumerate(examples, 1):
                rows.append({
                    "pair_id": f"{job_id}_R{index:02d}",
                    "job_id": job_id,
                    "role_id": role_id,
                    "job_description": description,
                    "resume_text": resume,
                    "label": label,
                    "split": split_map[role_id]
                })

    return rows


def validate_dataset(rows):
    if not rows:
        raise ValueError("Dataset is empty")

    pair_ids = set()
    pairs = set()
    role_splits = {}
    resume_splits = {}
    job_splits = {}

    for row in rows:
        if row["label"] not in (0, 1, 2):
            raise ValueError("Invalid label")

        if row["split"] not in ("train", "validation", "test"):
            raise ValueError("Invalid split")

        if not row["resume_text"] or not row["job_description"]:
            raise ValueError("Empty text found")

        if row["pair_id"] in pair_ids:
            raise ValueError("Duplicate pair ID")

        pair_ids.add(row["pair_id"])

        pair = (
            row["job_description"].strip().lower(),
            row["resume_text"].strip().lower()
        )

        if pair in pairs:
            raise ValueError("Duplicate resume-job pair")

        pairs.add(pair)

        role_id = row["role_id"]
        job_id = row["job_id"]
        split = row["split"]
        resume = row["resume_text"].strip().lower()
        job = row["job_description"].strip().lower()

        if role_id in role_splits and role_splits[role_id] != split:
            raise ValueError(f"Role leakage: {role_id}")

        role_splits[role_id] = split

        if resume in resume_splits and resume_splits[resume] != split:
            raise ValueError(
                f"Resume leakage across splits: {row['pair_id']}"
            )

        resume_splits[resume] = split

        if job in job_splits and job_splits[job] != split:
            raise ValueError(f"Job description leakage: {job_id}")

        job_splits[job] = split

    print("Dataset validation passed")
    print("No exact resume leakage across splits")
    print("No job description leakage across splits")
    print("No duplicate resume-job pairs")


def save_dataset(rows):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    output = DATA_DIR / "resume_job_pairs.csv"

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    print(f"Dataset saved: {output}")


def main():
    rows = build_dataset()
    validate_dataset(rows)
    save_dataset(rows)

    print(f"Total pairs: {len(rows)}")
    print(f"Total roles: {len(set(row['role_id'] for row in rows))}")
    print(f"Total jobs: {len(set(row['job_id'] for row in rows))}")
    print(f"Labels: {dict(Counter(row['label'] for row in rows))}")
    print(f"Splits: {dict(Counter(row['split'] for row in rows))}")


if __name__ == "__main__":
    main()