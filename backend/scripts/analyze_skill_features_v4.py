from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "skill_features_v4.csv"

FEATURES = [
    "skill_coverage",
    "missing_skill_ratio",
    "matched_skill_count",
    "missing_skill_count",
    "additional_skill_count",
    "job_skill_count"
]


def main():
    data = pd.read_csv(DATA_PATH)

    if set(data["split"].unique()) != {"train", "validation"}:
        raise ValueError("Unexpected dataset splits")

    print("Rows without recognized job skills:")
    print(
        data.assign(
            no_job_skills=data["job_skill_count"].eq(0)
        ).groupby("split")["no_job_skills"].sum()
    )

    print("\nMean features by split and label:")
    print(
        data.groupby(["split", "label"])[FEATURES]
        .mean()
        .round(3)
        .to_string()
    )

    print("\nValidation examples without recognized job skills:")
    print(
        data.loc[
            (data["split"] == "validation")
            & (data["job_skill_count"] == 0),
            ["pair_id", "label", "job_skill_count"]
        ].to_string(index=False)
    )


if __name__ == "__main__":
    main()