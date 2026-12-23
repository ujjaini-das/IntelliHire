
from pathlib import Path

import pandas as pd

from app.services.skill_gap_analyzer import analyze_skill_gap
from app.services.experience_weighted_matcher import (
    calculate_weighted_skill_match,
)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = (
    BASE_DIR
    / "data"
    / "experience_feature_evaluation_v1.csv"
)


def main():
    data = pd.read_csv(DATA_PATH)

    for label in [0, 1, 2]:
        subset = data[data["label"] == label]

        print("\n" + "=" * 80)
        print(f"LABEL {label}: {subset['label_name'].iloc[0]}")
        print("=" * 80)

        for _, row in subset.iterrows():
            resume = row["resume_text"]
            job = row["job_description"]

            match = calculate_weighted_skill_match(
                resume,
                job,
            )

            gap = analyze_skill_gap(
                resume,
                job,
            )

            total = len(gap["job_skills"])
            ordinary_coverage = (
                len(gap["matched_skills"]) / total
                if total else 0.0
            )

            print("\n" + "-" * 65)
            print(f"ID: {row['id']}")
            print(f"Role: {row['role']}")
            print(f"Reason: {row['label_reason']}")
            print(f"Ordinary coverage: {ordinary_coverage:.4f}")
            print(f"Weighted coverage: {match['weighted_coverage']:.4f}")

            print("\nRESUME:")
            print(resume)

            print("\nJOB DESCRIPTION:")
            print(job)

            print("\nSKILL EVIDENCE:")

            for skill, details in match["skill_details"].items():
                print(
                    f"{skill}: "
                    f"{details['experience_level']} "
                    f"(weight={details['weight']})"
                )


if __name__ == "__main__":
    main()
