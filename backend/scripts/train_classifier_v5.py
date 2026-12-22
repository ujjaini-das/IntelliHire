from pathlib import Path

import joblib
import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"

FEATURE_PATH = DATA_DIR / "skill_features_v4.csv"
MODEL_PATH = MODEL_DIR / "hybrid_classifier_v5.joblib"
REPORT_PATH = DATA_DIR / "validation_report_v5.txt"

FEATURES = [
    "semantic_similarity",
    "token_overlap",
    "skill_coverage",
    "matched_skill_count",
    "missing_skill_count",
    "job_skill_count"
]

LABEL_NAMES = [
    "Weak Match",
    "Partial Match",
    "Strong Match"
]


def main():
    data = pd.read_csv(FEATURE_PATH)

    if set(data["split"]) != {"train", "validation"}:
        raise ValueError("Unexpected dataset splits")

    if data[FEATURES + ["label"]].isna().any().any():
        raise ValueError("Missing feature or label values")

    train = data[data["split"] == "train"].copy()
    validation = data[data["split"] == "validation"].copy()

    train_roles = set(train["role_id"])
    validation_roles = set(validation["role_id"])

    if train_roles & validation_roles:
        raise ValueError("Role leakage detected")

    X_train = train[FEATURES]
    y_train = train["label"]

    X_validation = validation[FEATURES]
    y_validation = validation["label"]

    model = Pipeline([
        ("scaler", StandardScaler()),
        (
            "classifier",
            LogisticRegression(
                max_iter=2000,
                random_state=42
            )
        )
    ])

    model.fit(X_train, y_train)

    predictions = model.predict(X_validation)

    accuracy = accuracy_score(
        y_validation,
        predictions
    )

    macro_f1 = f1_score(
        y_validation,
        predictions,
        average="macro"
    )

    report = classification_report(
        y_validation,
        predictions,
        labels=[0, 1, 2],
        target_names=LABEL_NAMES,
        zero_division=0
    )

    matrix = confusion_matrix(
        y_validation,
        predictions,
        labels=[0, 1, 2]
    )

    output = (
        "IntelliHire V5 Validation Report\n"
        "================================\n\n"
        f"Training examples: {len(train)}\n"
        f"Validation examples: {len(validation)}\n"
        f"Features: {FEATURES}\n\n"
        f"Accuracy: {accuracy:.4f}\n"
        f"Macro F1: {macro_f1:.4f}\n\n"
        f"{report}\n"
        f"Confusion Matrix:\n{matrix}\n"
    )

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(
        {
            "model": model,
            "features": FEATURES
        },
        MODEL_PATH
    )

    REPORT_PATH.write_text(
        output,
        encoding="utf-8"
    )

    print(output)
    print(f"Model saved: {MODEL_PATH}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()