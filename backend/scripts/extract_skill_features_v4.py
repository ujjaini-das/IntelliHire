from pathlib import Path

import pandas as pd

from app.services.ml_predictor import calculate_token_overlap
from app.services.skill_gap_analyzer import analyze_skill_gap


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

SOURCE_PATH = DATA_DIR / "resume_job_pairs.csv"
FEATURE_PATH = DATA_DIR / "hybrid_features.csv"
OUTPUT_PATH = DATA_DIR / "skill_features_v4.csv"


def main():
    source = pd.read_csv(SOURCE_PATH)
    features = pd.read_csv(FEATURE_PATH)

    if source["pair_id"].duplicated().any():
        raise ValueError("Duplicate pair IDs in source dataset")

    if features["pair_id"].duplicated().any():
        raise ValueError("Duplicate pair IDs in feature dataset")

    source = source[
        source["split"].isin(["train", "validation"])
    ].copy()

    features = features[
        ["pair_id", "semantic_similarity"]
    ].copy()

    merged = source.merge(
        features,
        on="pair_id",
        how="left",
        validate="one_to_one"
    )

    if merged["semantic_similarity"].isna().any():
        raise ValueError("Missing semantic similarity values")

    rows = []

    for _, row in merged.iterrows():
        resume = row["resume_text"]
        job = row["job_description"]

        gap = analyze_skill_gap(resume, job)

        job_count = len(gap["job_skills"])
        matched_count = len(gap["matched_skills"])
        missing_count = len(gap["missing_skills"])

        rows.append({
            "pair_id": row["pair_id"],
            "job_id": row["job_id"],
            "role_id": row["role_id"],
            "label": row["label"],
            "split": row["split"],
            "semantic_similarity": row["semantic_similarity"],
            "token_overlap": round(
                calculate_token_overlap(resume, job), 6
            ),
            "skill_coverage": (
                matched_count / job_count
                if job_count else 0.0
            ),
            "missing_skill_ratio": (
                missing_count / job_count
                if job_count else 0.0
            ),
            "matched_skill_count": matched_count,
            "missing_skill_count": missing_count,
            "additional_skill_count": len(
                gap["additional_skills"]
            ),
            "job_skill_count": job_count
        })

    result = pd.DataFrame(rows)

    result.to_csv(OUTPUT_PATH, index=False)

    print("V4 feature generation completed")
    print(f"Saved to: {OUTPUT_PATH}")
    print(f"Total rows: {len(result)}")
    print(f"Split counts: {result['split'].value_counts().to_dict()}")
    print(f"Columns: {result.columns.tolist()}")
    print(result.head(3).to_string(index=False))


if __name__ == "__main__":
    main()