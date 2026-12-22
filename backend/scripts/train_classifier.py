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
MODEL_PATH = MODEL_DIR / "hybrid_classifier.joblib"

FEATURES = [
    "tfidf_similarity",
    "semantic_similarity"
]


def load_data():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    required = FEATURES + ["label", "split"]

    if df[required].isna().any().any():
        raise ValueError("Missing values found in dataset")

    train = df[df["split"] == "train"]
    validation = df[df["split"] == "validation"]

    if train.empty or validation.empty:
        raise ValueError("Training or validation dataset is empty")

    return train, validation


def train_model():
    train, validation = load_data()

    X_train = train[FEATURES]
    y_train = train["label"]

    X_val = validation[FEATURES]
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

    print("Model training completed successfully")
    print(f"Training records: {len(train)}")
    print(f"Validation records: {len(validation)}")

    print("\nTraining metrics:")
    print(f"Accuracy: {accuracy_score(y_train, train_predictions):.4f}")
    print(f"Macro F1: {f1_score(y_train, train_predictions, average='macro'):.4f}")

    print("\nValidation metrics:")
    print(f"Accuracy: {accuracy_score(y_val, val_predictions):.4f}")
    print(f"Macro F1: {f1_score(y_val, val_predictions, average='macro'):.4f}")

    print("\nValidation classification report:")
    print(classification_report(
        y_val,
        val_predictions,
        labels=[0, 1, 2],
        zero_division=0
    ))

    print("Validation confusion matrix:")
    print(confusion_matrix(
        y_val,
        val_predictions,
        labels=[0, 1, 2]
    ))

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    print(f"\nModel saved: {MODEL_PATH}")


if __name__ == "__main__":
    train_model()