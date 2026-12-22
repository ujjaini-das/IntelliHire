
from pathlib import Path

import pandas as pd

from app.services.skill_gap_analyzer import analyze_skill_gap
from app.services.skill_extractor import extract_skills


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

FEATURE_PATH = DATA_DIR / "skill_features_v4.csv"
SOURCE_PATH = DATA_DIR / "resume_job_pairs.csv"


def test_additional_skills():
    resume = (
        "Experienced in Python, SQL, Docker and React."
    )

    job = (
        "Required skills: Python, SQL and AWS."
    )

    result = analyze_skill_gap(resume, job)

    assert set(result["matched_skills"]) == {
        "Python", "SQL"
    }

    assert set(result["missing_skills"]) == {
        "AWS"
    }

    assert set(result["additional_skills"]) == {
        "Docker", "React"
    }

    print("Additional skill test: PASSED")
    print(f"Matched skills: {result['matched_skills']}")
    print(f"Missing skills: {result['missing_skills']}")
    print(f"Additional skills: {result['additional_skills']}")


def validate_feature_relationships(features):
    count_valid = (
        features["matched_skill_count"]
        + features["missing_skill_count"]
        == features["job_skill_count"]
    )

    if not count_valid.all():
        raise ValueError(
            "Matched and missing counts do not equal job skill count"
        )

    recognized = features[
        features["job_skill_count"] > 0
    ]

    ratio_sum = (
        recognized["skill_coverage"]
        + recognized["missing_skill_ratio"]
    )

    if not ratio_sum.sub(1.0).abs().lt(0.00001).all():
        raise ValueError(
            "Skill coverage and missing ratio do not sum to 1"
        )

    if not features["skill_coverage"].between(0, 1).all():
        raise ValueError("Invalid skill coverage")

    if not features["missing_skill_ratio"].between(0, 1).all():
        raise ValueError("Invalid missing skill ratio")

    print("Feature relationship checks: PASSED")


def inspect_job_skill_counts(features, source):
    unusual = features[
        features["job_skill_count"] > 3
    ]

    print("\nJobs with more than 3 recognized skills:")

    if unusual.empty:
        print("None")
        return

    jobs = (
        unusual[["job_id", "job_skill_count"]]
        .drop_duplicates()
        .merge(
            source[
                ["job_id", "job_description"]
            ].drop_duplicates(),
            on="job_id",
            how="left",
            validate="one_to_one"
        )
    )

    for _, row in jobs.iterrows():
        skills = extract_skills(row["job_description"])

        print(f"\nJob ID: {row['job_id']}")
        print(f"Recognized skills: {skills}")
        print(f"Job description: {row['job_description']}")


def main():
    features = pd.read_csv(FEATURE_PATH)
    source = pd.read_csv(SOURCE_PATH)

    print("Running skill feature validation\n")

    if features["pair_id"].duplicated().any():
        raise ValueError("Duplicate pair IDs")

    if set(features["split"]) != {"train", "validation"}:
        raise ValueError("Unexpected split in V4 features")

    train_roles = set(
        features.loc[
            features["split"] == "train",
            "role_id"
        ]
    )

    validation_roles = set(
        features.loc[
            features["split"] == "validation",
            "role_id"
        ]
    )

    if train_roles & validation_roles:
        raise ValueError("Role leakage detected")

    print("Split integrity checks: PASSED")

    test_additional_skills()

    print()
    validate_feature_relationships(features)

    print("\nJob skill count distribution:")
    print(
        features.groupby(
            ["split", "job_skill_count"]
        ).size()
    )

    print("\nAdditional skill count distribution:")
    print(
        features.groupby(
            ["split", "additional_skill_count"]
        ).size()
    )

    inspect_job_skill_counts(features, source)

    print("\nValidation completed successfully")


if __name__ == "__main__":
    main()
