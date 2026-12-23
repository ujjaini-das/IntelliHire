
from pathlib import Path

import pandas as pd

from app.services.skill_gap_analyzer import analyze_skill_gap

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "experience_feature_evaluation_v1.csv"

FEATURES = [
    "unweighted_skill_coverage",
    "weighted_skill_coverage",
    "skill_evidence_gap",
    "negated_skill_count",
    "learning_skill_count",
    "conflicting_skill_count",
]


def main():
    data = pd.read_csv(DATA_PATH)

    if data.empty:
        raise ValueError("Evaluation dataset is empty")

    coverage = []

    for _, row in data.iterrows():
        gap = analyze_skill_gap(
            row["resume_text"],
            row["job_description"],
        )

        total = len(gap["job_skills"])
        matched = len(gap["matched_skills"])

        coverage.append(
            matched / total if total else 0.0
        )

    data["unweighted_skill_coverage"] = coverage

    print("IntelliHire Experience Feature Diagnostics")
    print("=" * 55)
    print(f"Examples: {len(data)}")
    print(f"Roles: {data['role'].nunique()}")

    print("\nMean features by class:")
    print(
        data.groupby("label")[FEATURES]
        .mean()
        .round(4)
        .to_string()
    )

    print("\nCorrelation with class label:")
    print(
        data[FEATURES]
        .corrwith(data["label"])
        .round(4)
        .to_string()
    )

    print("\nFeature correlation matrix:")
    print(
        data[FEATURES]
        .corr()
        .round(4)
        .to_string()
    )

    print("\nNonzero examples per feature:")
    print(
        data[FEATURES]
        .ne(0)
        .sum()
        .to_string()
    )

    print("\nClass distribution:")
    print(
        data["label"]
        .value_counts()
        .sort_index()
        .to_string()
    )

    print("\nFeatures with zero variance:")
    constant = [
        feature
        for feature in FEATURES
        if data[feature].nunique() <= 1
    ]
    print(constant)


if __name__ == "__main__":
    main()
