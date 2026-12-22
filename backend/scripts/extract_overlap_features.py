from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from load_dataset import load_dataset, split_dataset


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_PATH = DATA_DIR / "hybrid_features_v2.csv"


def token_overlap(text_a, text_b, analyzer):
    tokens_a = set(analyzer(text_a))
    tokens_b = set(analyzer(text_b))

    union = tokens_a | tokens_b

    if not union:
        return 0.0

    return len(tokens_a & tokens_b) / len(union)


def main():
    rows = load_dataset()
    splits = split_dataset(rows)

    analyzer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2)
    ).build_analyzer()

    records = []

    for split_name in ["train", "validation"]:
        for row in splits[split_name]:
            records.append({
                "pair_id": row["pair_id"],
                "token_overlap": token_overlap(
                    row["resume_text"],
                    row["job_description"],
                    analyzer
                )
            })

    overlap = pd.DataFrame(records)
    hybrid = pd.read_csv(DATA_DIR / "hybrid_features.csv")

    hybrid = hybrid[
        hybrid["split"].isin(["train", "validation"])
    ].copy()

    if set(hybrid["pair_id"]) != set(overlap["pair_id"]):
        raise ValueError("Pair IDs do not match")

    combined = hybrid.merge(
        overlap,
        on="pair_id",
        how="inner",
        validate="one_to_one"
    )

    if combined["token_overlap"].isna().any():
        raise ValueError("Missing token overlap values")

    combined.to_csv(OUTPUT_PATH, index=False)

    print("Token overlap extraction completed")
    print(f"Total records: {len(combined)}")
    print(f"Saved to: {OUTPUT_PATH}")

    print("\nMean features by split and class:")
    print(
        combined.groupby(["split", "label"])[
            ["tfidf_similarity", "semantic_similarity", "token_overlap"]
        ].mean().round(4).to_string()
    )


if __name__ == "__main__":
    main()