import csv
from pathlib import Path
from sentence_transformers import SentenceTransformer
from load_dataset import load_dataset, split_dataset, check_leakage

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BASE_DIR / "data" / "semantic_features.csv"
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def extract_features(rows, model):
    resume_texts = [row["resume_text"] for row in rows]
    job_texts = [row["job_description"] for row in rows]

    resume_embeddings = model.encode(
        resume_texts,
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    job_embeddings = model.encode(
        job_texts,
        batch_size=16,
        normalize_embeddings=True,
        convert_to_numpy=True,
        show_progress_bar=True
    )

    similarities = (
        resume_embeddings * job_embeddings
    ).sum(axis=1)

    features = []

    for row, score in zip(rows, similarities):
        features.append({
            "pair_id": row["pair_id"],
            "job_id": row["job_id"],
            "role_id": row["role_id"],
            "label": row["label"],
            "split": row["split"],
            "semantic_similarity": round(float(score), 6)
        })

    return features


def save_features(features):
    if not features:
        raise ValueError("No features to save")

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with OUTPUT_PATH.open(
        "w", newline="", encoding="utf-8"
    ) as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(features[0])
        )

        writer.writeheader()
        writer.writerows(features)

    print(f"\nFeatures saved: {OUTPUT_PATH}")


def main():
    rows = load_dataset()
    splits = split_dataset(rows)
    check_leakage(splits)

    print("Dataset validation passed")
    print(f"Loading model: {MODEL_NAME}")

    model = SentenceTransformer(MODEL_NAME)

    print("Semantic model loaded successfully")

    all_features = []

    for split_name, split_rows in splits.items():
        print(f"\nProcessing {split_name.upper()}")

        features = extract_features(split_rows, model)
        all_features.extend(features)

        scores = [
            row["semantic_similarity"]
            for row in features
        ]

        print(f"Records: {len(features)}")
        print(f"Minimum similarity: {min(scores):.4f}")
        print(f"Maximum similarity: {max(scores):.4f}")
        print(
            f"Average similarity: "
            f"{sum(scores) / len(scores):.4f}"
        )

    save_features(all_features)

    print(f"Total feature records: {len(all_features)}")


if __name__ == "__main__":
    main()