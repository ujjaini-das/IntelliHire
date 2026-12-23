
from pathlib import Path

import pandas as pd

from app.services.experience_features import (
    EXPERIENCE_FEATURES,
    extract_experience_features,
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

DATA_PATH = DATA_DIR / "realistic_validation_v1.csv"
RESULT_PATH = DATA_DIR / "experience_feature_evaluation_v1.csv"
REPORT_PATH = DATA_DIR / "experience_feature_report_v1.txt"

LABEL_NAMES = {
    0: "Weak Match",
    1: "Partial Match",
    2: "Strong Match",
}


def main():
    data = pd.read_csv(DATA_PATH)

    required_columns = [
        "id",
        "role",
        "resume_text",
        "job_description",
        "label",
        "label_reason",
    ]

    missing_columns = set(required_columns) - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    if data.empty:
        raise ValueError("Challenge dataset is empty")

    if data[required_columns].isna().any().any():
        raise ValueError("Missing values in challenge dataset")

    if data["id"].duplicated().any():
        raise ValueError("Duplicate example IDs found")

    if not data["label"].isin([0, 1, 2]).all():
        raise ValueError("Invalid class labels")

    rows = []

    for _, row in data.iterrows():
        features = extract_experience_features(
            row["resume_text"],
            row["job_description"],
        )

        rows.append({
            **row.to_dict(),
            **features,
        })

    results = pd.DataFrame(rows)

    results["label_name"] = results["label"].map(
        LABEL_NAMES
    )

    summary = (
        results.groupby(["label", "label_name"])[
            EXPERIENCE_FEATURES
        ]
        .mean()
        .round(4)
    )

    distributions = (
        results[EXPERIENCE_FEATURES]
        .describe()
        .round(4)
    )

    correlations = (
        results[EXPERIENCE_FEATURES]
        .corrwith(results["label"])
        .round(4)
    )

    report_parts = [
        "IntelliHire Experience Feature Evaluation V1",
        "=" * 55,
        f"Examples: {len(results)}",
        f"Roles: {results['role'].nunique()}",
        "",
        "Mean features by match class:",
        summary.to_string(),
        "",
        "Feature distributions:",
        distributions.to_string(),
        "",
        "Correlation with ordered class label:",
        correlations.to_string(),
    ]

    output = "\n".join(report_parts)

    results.to_csv(
        RESULT_PATH,
        index=False,
        encoding="utf-8",
    )

    REPORT_PATH.write_text(
        output,
        encoding="utf-8",
    )

    print(output)
    print(f"\nDetailed results saved: {RESULT_PATH}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
