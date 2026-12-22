import csv
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from load_dataset import load_dataset, split_dataset, check_leakage

BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_PATH = BASE_DIR / "data" / "tfidf_features.csv"


def create_vectorizer(train_rows):
    documents = []

    for row in train_rows:
        documents.append(row["resume_text"])
        documents.append(row["job_description"])

    vectorizer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        sublinear_tf=True
    )

    vectorizer.fit(documents)

    return vectorizer


def extract_features(rows, vectorizer):
    resume_texts = [row["resume_text"] for row in rows]
    job_texts = [row["job_description"] for row in rows]

    resume_vectors = vectorizer.transform(resume_texts)
    job_vectors = vectorizer.transform(job_texts)

    similarities = resume_vectors.multiply(job_vectors).sum(axis=1)
    similarities = similarities.A1

    features = []

    for row, score in zip(rows, similarities):
        features.append({
            "pair_id": row["pair_id"],
            "job_id": row["job_id"],
            "role_id": row["role_id"],
            "label": row["label"],
            "split": row["split"],
            "tfidf_similarity": round(float(score), 6)
        })

    return features


def save_features(features):
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_PATH.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(features[0]))
        writer.writeheader()
        writer.writerows(features)

    print(f"\nFeatures saved: {OUTPUT_PATH}")


def main():
    rows = load_dataset()
    splits = split_dataset(rows)
    check_leakage(splits)

    vectorizer = create_vectorizer(splits["train"])

    print("TF-IDF vectorizer fitted on training data only")
    print(f"Vocabulary size: {len(vectorizer.vocabulary_)}")

    all_features = []

    for split_name, split_rows in splits.items():
        features = extract_features(split_rows, vectorizer)
        all_features.extend(features)

        scores = [row["tfidf_similarity"] for row in features]

        print(f"\n{split_name.upper()}")
        print(f"Records: {len(features)}")
        print(f"Minimum similarity: {min(scores):.4f}")
        print(f"Maximum similarity: {max(scores):.4f}")
        print(f"Average similarity: {sum(scores) / len(scores):.4f}")

    save_features(all_features)

    print(f"Total feature records: {len(all_features)}")


if __name__ == "__main__":
    main()