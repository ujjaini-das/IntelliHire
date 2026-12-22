from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"

FEATURE_PATH = DATA_DIR / "skill_features_v4.csv"
MODEL_PATH = MODEL_DIR / "hybrid_classifier_v5.joblib"

LABEL_NAMES = [
    "Weak Match",
    "Partial Match",
    "Strong Match"
]


def baseline_predict(coverage):
    if coverage == 0:
        return 0
    if coverage == 1:
        return 2
    return 1


def main():
    data = pd.read_csv(FEATURE_PATH)

    validation = data[
        data["split"] == "validation"
    ].copy()

    if validation.empty:
        raise ValueError("Validation dataset is empty")

    if validation["job_skill_count"].eq(0).any():
        raise ValueError("Unrecognized job skills found")

    saved = joblib.load(MODEL_PATH)

    model = saved["model"]
    features = saved["features"]

    X = validation[features]
    y = validation["label"]

    ml_predictions = model.predict(X)

    baseline_predictions = validation[
        "skill_coverage"
    ].apply(baseline_predict)

    for name, predictions in [
        ("Rule-based baseline", baseline_predictions),
        ("V5 ML classifier", ml_predictions)
    ]:
        accuracy = accuracy_score(y, predictions)

        macro_f1 = f1_score(
            y,
            predictions,
            average="macro"
        )

        print(f"\n{name}")
        print("=" * 35)
        print(f"Accuracy: {accuracy:.4f}")
        print(f"Macro F1: {macro_f1:.4f}")

        print(
            classification_report(
                y,
                predictions,
                labels=[0, 1, 2],
                target_names=LABEL_NAMES,
                zero_division=0
            )
        )

        print("Confusion Matrix:")
        print(
            confusion_matrix(
                y,
                predictions,
                labels=[0, 1, 2]
            )
        )

    comparison = validation[
        ["pair_id", "label", "skill_coverage"]
    ].copy()

    comparison["baseline_prediction"] = baseline_predictions
    comparison["ml_prediction"] = ml_predictions

    disagreements = comparison[
        comparison["baseline_prediction"]
        != comparison["ml_prediction"]
    ]

    print(f"\nValidation examples: {len(validation)}")
    print(f"Model disagreements: {len(disagreements)}")

    if not disagreements.empty:
        print(disagreements.to_string(index=False))


if __name__ == "__main__":
    main()