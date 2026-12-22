from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data"
MODEL_PATH = BASE_DIR / "models" / "hybrid_classifier_v3.joblib"
REPORT_PATH = DATA_DIR / "test_evaluation_report.txt"
FEATURE_PATH = DATA_DIR / "test_features_v3.csv"

FEATURES = [
    "semantic_similarity",
    "token_overlap"
]


def token_overlap(text_a, text_b, analyzer):
    tokens_a = set(analyzer(text_a))
    tokens_b = set(analyzer(text_b))

    union = tokens_a | tokens_b

    if not union:
        return 0.0

    return len(tokens_a & tokens_b) / len(union)


def main():
    pairs = pd.read_csv(DATA_DIR / "resume_job_pairs.csv")
    semantic = pd.read_csv(DATA_DIR / "semantic_features.csv")

    test = pairs[pairs["split"] == "test"].copy()
    semantic_test = semantic[
        semantic["split"] == "test"
    ].copy()

    if len(test) != 72 or len(semantic_test) != 72:
        raise ValueError("Expected 72 test records")

    if set(test["pair_id"]) != set(semantic_test["pair_id"]):
        raise ValueError("Test pair IDs do not match")

    test = test.merge(
        semantic_test[["pair_id", "semantic_similarity"]],
        on="pair_id",
        how="inner",
        validate="one_to_one"
    )

    analyzer = TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2)
    ).build_analyzer()

    test["token_overlap"] = [
        token_overlap(resume, job, analyzer)
        for resume, job in zip(
            test["resume_text"],
            test["job_description"]
        )
    ]

    if test[FEATURES].isna().any().any():
        raise ValueError("Missing test feature values")

    model = joblib.load(MODEL_PATH)

    X_test = test[FEATURES]
    y_test = test["label"]

    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)
    macro_f1 = f1_score(
        y_test,
        predictions,
        average="macro",
        zero_division=0
    )

    report = classification_report(
        y_test,
        predictions,
        labels=[0, 1, 2],
        zero_division=0
    )

    matrix = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1, 2]
    )

    output = (
        "Hybrid V3 - Final Test Evaluation\n"
        f"Test records: {len(test)}\n"
        f"Accuracy: {accuracy:.4f}\n"
        f"Macro F1: {macro_f1:.4f}\n\n"
        f"Classification report:\n{report}\n"
        f"Confusion matrix:\n{matrix}\n"
    )

    print(output)

    test["predicted_label"] = predictions

    test[
        [
            "pair_id",
            "job_id",
            "role_id",
            "label",
            "semantic_similarity",
            "token_overlap",
            "predicted_label"
        ]
    ].to_csv(FEATURE_PATH, index=False)

    REPORT_PATH.write_text(output, encoding="utf-8")

    print("Test evaluation completed")
    print("Report saved:", REPORT_PATH)
    print("Predictions saved:", FEATURE_PATH)


if __name__ == "__main__":
    main()