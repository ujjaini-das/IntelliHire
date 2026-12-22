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
DATA_PATH = BASE_DIR / "data" / "hybrid_features.csv"
MODEL_DIR = BASE_DIR / "models"

EXPERIMENTS = {
    "hybrid": [
        "tfidf_similarity",
        "semantic_similarity"
    ],
    "semantic_only": [
        "semantic_similarity"
    ]
}


def main():
    df = pd.read_csv(DATA_PATH)

    train = df[df["split"] == "train"].copy()
    validation = df[df["split"] == "validation"].copy()

    if train.empty or validation.empty:
        raise ValueError("Training or validation data is empty")

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    results = []

    for name, features in EXPERIMENTS.items():
        X_train = train[features]
        y_train = train["label"]

        X_val = validation[features]
        y_val = validation["label"]

        model = Pipeline([
            ("scaler", StandardScaler()),
            ("classifier", LogisticRegression(
                max_iter=1000,
                random_state=42
            ))
        ])

        model.fit(X_train, y_train)

        train_predictions = model.predict(X_train)
        val_predictions = model.predict(X_val)

        train_accuracy = accuracy_score(
            y_train, train_predictions
        )

        val_accuracy = accuracy_score(
            y_val, val_predictions
        )

        val_f1 = f1_score(
            y_val,
            val_predictions,
            labels=[0, 1, 2],
            average="macro",
            zero_division=0
        )

        print(f"\n{'=' * 60}")
        print(f"MODEL: {name.upper()}")
        print(f"{'=' * 60}")

        print(f"Features: {features}")
        print(f"Training accuracy: {train_accuracy:.4f}")
        print(f"Validation accuracy: {val_accuracy:.4f}")
        print(f"Validation macro F1: {val_f1:.4f}")

        print("\nClassification report:")
        print(classification_report(
            y_val,
            val_predictions,
            labels=[0, 1, 2],
            zero_division=0
        ))

        print("Confusion matrix:")
        print(confusion_matrix(
            y_val,
            val_predictions,
            labels=[0, 1, 2]
        ))

        model_path = MODEL_DIR / f"{name}_comparison.joblib"
        joblib.dump(model, model_path)

        results.append({
            "model": name,
            "train_accuracy": train_accuracy,
            "validation_accuracy": val_accuracy,
            "validation_macro_f1": val_f1
        })

        print(f"Model saved: {model_path}")

    print(f"\n{'=' * 60}")
    print("MODEL COMPARISON")
    print(f"{'=' * 60}")

    results_df = pd.DataFrame(results)
    print(results_df.round(4).to_string(index=False))


if __name__ == "__main__":
    main()