from sklearn.feature_extraction.text import TfidfVectorizer

from load_dataset import load_dataset, split_dataset


def token_overlap(text_a, text_b, analyzer):
    tokens_a = set(analyzer(text_a))
    tokens_b = set(analyzer(text_b))

    union = tokens_a | tokens_b

    if not union:
        return 0.0

    return len(tokens_a & tokens_b) / len(union)


def vocabulary_coverage(text, analyzer, vocabulary):
    tokens = set(analyzer(text))

    if not tokens:
        return 0.0

    return len(tokens & vocabulary) / len(tokens)


def main():
    rows = load_dataset()
    splits = split_dataset(rows)

    train_rows = splits["train"]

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

    analyzer = vectorizer.build_analyzer()
    vocabulary = set(vectorizer.vocabulary_)

    print(f"Training vocabulary size: {len(vocabulary)}")

    for split_name in ["train", "validation"]:
        split_rows = splits[split_name]

        if not split_rows:
            raise ValueError(f"No records found for {split_name}")

        print(f"\n{'=' * 60}")
        print(f"{split_name.upper()} VOCABULARY ANALYSIS")
        print(f"{'=' * 60}")

        for label in [0, 1, 2]:
            class_rows = [
                row for row in split_rows
                if int(row["label"]) == label
            ]

            if not class_rows:
                continue

            resume_coverage = []
            job_coverage = []
            overlap_scores = []

            for row in class_rows:
                resume = row["resume_text"]
                job = row["job_description"]

                resume_coverage.append(
                    vocabulary_coverage(
                        resume, analyzer, vocabulary
                    )
                )

                job_coverage.append(
                    vocabulary_coverage(
                        job, analyzer, vocabulary
                    )
                )

                overlap_scores.append(
                    token_overlap(resume, job, analyzer)
                )

            print(f"\nClass {label}")
            print(f"Records: {len(class_rows)}")
            print(
                "Average resume vocabulary coverage: "
                f"{sum(resume_coverage) / len(resume_coverage):.4f}"
            )
            print(
                "Average job vocabulary coverage: "
                f"{sum(job_coverage) / len(job_coverage):.4f}"
            )
            print(
                "Average token overlap: "
                f"{sum(overlap_scores) / len(overlap_scores):.4f}"
            )


if __name__ == "__main__":
    main()