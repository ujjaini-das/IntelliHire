from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "data" / "hybrid_features.csv"

FEATURES = [
    "tfidf_similarity",
    "semantic_similarity"
]


def main():
    df = pd.read_csv(DATA_PATH)

    for split in ["train", "validation"]:
        subset = df[df["split"] == split]

        if subset.empty:
            raise ValueError(f"No records found for {split}")

        print(f"\n{'=' * 60}")
        print(f"{split.upper()} FEATURE ANALYSIS")
        print(f"{'=' * 60}")

        print("\nMean similarity by class:")
        print(
            subset.groupby("label")[FEATURES]
            .mean()
            .round(4)
            .to_string()
        )

        print("\nSimilarity ranges by class:")
        print(
            subset.groupby("label")[FEATURES]
            .agg(["min", "max", "std"])
            .round(4)
            .to_string()
        )

        print("\nClass distribution by role:")
        print(
            pd.crosstab(subset["role_id"], subset["label"])
            .to_string()
        )

        print("\nMean similarity by role and class:")
        print(
            subset.groupby(["role_id", "label"])[FEATURES]
            .mean()
            .round(4)
            .to_string()
        )


if __name__ == "__main__":
    main()