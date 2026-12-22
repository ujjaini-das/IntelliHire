
from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

INPUT_PATH = DATA_DIR / "realistic_evaluation_v1.csv"
OUTPUT_PATH = DATA_DIR / "realistic_error_analysis_v1.txt"

PREDICTION_COLUMNS = {
    "Baseline": "baseline_prediction",
    "V3": "v3_prediction",
    "V5": "v5_prediction"
}

LABEL_NAMES = {
    0: "Weak Match",
    1: "Partial Match",
    2: "Strong Match"
}


def main():
    data = pd.read_csv(INPUT_PATH)

    report = [
        "IntelliHire Realistic Error Analysis",
        "=" * 45,
        f"Total examples: {len(data)}",
        ""
    ]

    for name, column in PREDICTION_COLUMNS.items():
        incorrect = data[data[column] != data["label"]]
        overestimated = data[data[column] > data["label"]]
        underestimated = data[data[column] < data["label"]]

        false_strong = data[
            (data[column] == 2) & (data["label"] != 2)
        ]

        report.extend([
            f"{name} error summary",
            "-" * 35,
            f"Incorrect predictions: {len(incorrect)}",
            f"Overestimated matches: {len(overestimated)}",
            f"Underestimated matches: {len(underestimated)}",
            f"False strong matches: {len(false_strong)}",
            ""
        ])

        report.append("Incorrect predictions by role:")

        role_counts = incorrect.groupby("role").size()

        report.append(
            role_counts.to_string()
            if not role_counts.empty
            else "No errors"
        )

        report.append("")

    critical_errors = data[
        (data["label"] == 0)
        & (data["v5_prediction"] == 2)
    ]

    report.extend([
        "V5 weak-to-strong errors",
        "=" * 45,
        f"Count: {len(critical_errors)}",
        ""
    ])

    for _, row in critical_errors.iterrows():
        report.extend([
            f"ID: {row['id']}",
            f"Role: {row['role']}",
            f"Resume: {row['resume_text']}",
            f"Job: {row['job_description']}",
            f"Skill coverage: {row['skill_coverage']:.4f}",
            f"Expected: {LABEL_NAMES[int(row['label'])]}",
            f"Predicted: {LABEL_NAMES[int(row['v5_prediction'])]}",
            f"Reason: {row['label_reason']}",
            ""
        ])

    output = "\n".join(report)

    OUTPUT_PATH.write_text(output, encoding="utf-8")

    print(output)
    print(f"\nReport saved: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
