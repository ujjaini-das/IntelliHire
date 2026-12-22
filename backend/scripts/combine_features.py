from pathlib import Path

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

TFIDF_PATH = DATA_DIR / "tfidf_features.csv"
SEMANTIC_PATH = DATA_DIR / "semantic_features.csv"
OUTPUT_PATH = DATA_DIR / "hybrid_features.csv"

METADATA_COLUMNS = [
    "pair_id",
    "job_id",
    "role_id",
    "label",
    "split"
]


def load_features(path, feature_column):
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    df = pd.read_csv(path)

    required_columns = METADATA_COLUMNS + [feature_column]
    missing_columns = set(required_columns) - set(df.columns)

    if missing_columns:
        raise ValueError(f"Missing columns in {path.name}: {missing_columns}")

    df = df[required_columns].copy()

    if df.isna().any().any():
        raise ValueError(f"Missing values found in {path.name}")

    if df["pair_id"].duplicated().any():
        raise ValueError(f"Duplicate pair IDs found in {path.name}")

    df[feature_column] = pd.to_numeric(
        df[feature_column], errors="raise"
    )

    if not np.isfinite(df[feature_column]).all():
        raise ValueError(f"Invalid similarity values in {path.name}")

    return df


def combine_features():
    tfidf = load_features(TFIDF_PATH, "tfidf_similarity")
    semantic = load_features(SEMANTIC_PATH, "semantic_similarity")

    if set(tfidf["pair_id"]) != set(semantic["pair_id"]):
        raise ValueError("Pair IDs do not match between feature files")

    combined = tfidf.merge(
        semantic,
        on="pair_id",
        how="inner",
        suffixes=("_tfidf", "_semantic"),
        validate="one_to_one"
    )

    for column in METADATA_COLUMNS[1:]:
        left = combined[f"{column}_tfidf"]
        right = combined[f"{column}_semantic"]

        if not left.equals(right):
            raise ValueError(f"Mismatch detected in {column}")

        combined[column] = left

    combined = combined[
        METADATA_COLUMNS + [
            "tfidf_similarity",
            "semantic_similarity"
        ]
    ]

    expected_splits = {
        "train": 252,
        "validation": 36,
        "test": 72
    }

    actual_splits = combined["split"].value_counts().to_dict()

    if actual_splits != expected_splits:
        raise ValueError(f"Unexpected split counts: {actual_splits}")

    if not combined["label"].isin([0, 1, 2]).all():
        raise ValueError("Invalid class labels found")

    combined.to_csv(OUTPUT_PATH, index=False)

    print("Feature combination completed successfully")
    print(f"Total records: {len(combined)}")
    print(f"Features: tfidf_similarity, semantic_similarity")
    print(f"Saved to: {OUTPUT_PATH}")

    print("\nSplit distribution:")
    print(combined["split"].value_counts())

    print("\nLabel distribution:")
    print(pd.crosstab(combined["split"], combined["label"]))

    print("\nSample records:")
    print(combined.head().to_string(index=False))


if __name__ == "__main__":
    combine_features()