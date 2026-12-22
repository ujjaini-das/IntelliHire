from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler


BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "skill_features_v4.csv"
MODEL_PATH = BASE_DIR / "models" / "hybrid_classifier_v4.joblib"
REPORT_PATH = BASE_DIR / "data" / "validation_report_v4.txt"

FEATURES = [
    "semantic_similarity",
    "token_overlap",
    "skill_coverage",
    "missing_skill_ratio",
    "matched_skill_count",
    "missing_skill_count",
    "additional_skill_count",
    "job_skill_count"
]

LABELS = [0, 1, 2]

LABEL_NAMES = [
    "Weak Match",
    "Partial Match",
    "Strong Match"
]


def main():
    data = pd.read_csv(DATA_PATH)

    if data["pair_id"].duplicated().any():
        raise ValueError("Duplicate pair IDs found")

    if set(data["split"].unique()) != {"train", "validation"}:
        raise ValueError("Unexpected dataset splits")

    train = data[data["split"] == "train"].copy()
    validation = data[data["split"] == "validation"].copy()

    if train.empty or validation.empty:
        raise ValueError("Training or validation split is empty")

    if set(train["role_id"]) & set(validation["role_id"]):
        raise ValueError("Role leakage between splits")

    X_train = train[FEATURES]
    y_train = train["label"]

    X_val = validation[FEATURES]
    y_val = validation["label"]

    if X_train.isna().any().any() or X_val.isna().any().any():
        raise ValueError("Missing feature values found")

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", LogisticRegression(
            max_iter=2000,
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    accuracy = accuracy_score(y_val, predictions)
    macro_f1 = f1_score(
        y_val,
        predictions,
        labels=LABELS,
        average="macro",
        zero_division=0
    )

    matrix = confusion_matrix(
        y_val,
        predictions,
        labels=LABELS
    )

    report = classification_report(
        y_val,
        predictions,
        labels=LABELS,
        target_names=LABEL_NAMES,
        zero_division=0
    )

    results = (
        f"V4 Validation Results\n"
        f"Training rows: {len(train)}\n"
        f"Validation rows: {len(validation)}\n"
        f"Accuracy: {accuracy:.4f}\n"
        f"Macro F1: {macro_f1:.4f}\n\n"
        f"Confusion matrix:\n{matrix}\n\n"
        f"Classification report:\n{report}"
    )

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)
    REPORT_PATH.write_text(results, encoding="utf-8")

    print(results)
    print(f"Model saved: {MODEL_PATH}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()