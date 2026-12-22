from pathlib import Path

import pandas as pd
import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    f1_score,
    classification_report,
    confusion_matrix
)

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "hybrid_features_v2.csv"
MODEL_PATH = BASE_DIR / "models" / "hybrid_classifier_v3.joblib"

FEATURES = [
    "semantic_similarity",
    "token_overlap"
]


def main():
    df = pd.read_csv(DATA_PATH)

    train = df[df["split"] == "train"]
    validation = df[df["split"] == "validation"]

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

    print("\nHybrid V3 training completed")
    print("Features:", FEATURES)
    print("Training records:", len(train))
    print("Validation records:", len(validation))

    print("\nTraining metrics:")
    print("Accuracy:", round(
        accuracy_score(y_train, train_predictions), 4
    ))
    print("Macro F1:", round(
        f1_score(y_train, train_predictions, average="macro"), 4
    ))

    print("\nValidation metrics:")
    print("Accuracy:", round(
        accuracy_score(y_val, val_predictions), 4
    ))
    print("Macro F1:", round(
        f1_score(y_val, val_predictions, average="macro"), 4
    ))

    print("\nValidation classification report:")
    print(classification_report(
        y_val, val_predictions, zero_division=0
    ))

    print("Validation confusion matrix:")
    print(confusion_matrix(y_val, val_predictions))

    print("Feature coefficients:")
    print(model.named_steps["classifier"].coef_)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)

    print("\nModel saved:", MODEL_PATH)


if __name__ == "__main__":
    main()