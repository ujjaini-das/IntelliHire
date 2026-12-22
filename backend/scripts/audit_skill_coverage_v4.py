from pathlib import Path

import pandas as pd


def main():
    path = Path("data/skill_features_v4.csv")
    df = pd.read_csv(path)

    print("\nDataset shape:")
    print(df.shape)

    print("\nAvailable columns:")
    print(df.columns.tolist())

    print("\nRows by split:")
    print(df["split"].value_counts())

    missing = df[df["job_skill_count"] == 0]

    print("\nRows without recognized job skills:")
    print(missing.groupby("split").size())

    print("\nMissing skills by label:")
    print(
        missing.groupby(["split", "label"])
        .size()
        .to_string()
    )

    role_columns = [
        col for col in df.columns
        if "role" in col.lower()
        or "job_id" in col.lower()
    ]

    print("\nPossible role or job ID columns:")
    print(role_columns)

    for col in role_columns:
        print(f"\nMissing skills grouped by {col}:")
        print(
            missing.groupby(["split", col], dropna=False)
            .size()
            .sort_values(ascending=False)
            .to_string()
        )

    print("\nFeature ranges:")
    features = [
        "skill_coverage",
        "missing_skill_ratio",
        "matched_skill_count",
        "missing_skill_count",
        "additional_skill_count",
        "job_skill_count"
    ]

    print(
        df.groupby("split")[features]
        .agg(["min", "max", "mean", "std"])
        .round(3)
        .to_string()
    )


if __name__ == "__main__":
    main()
    