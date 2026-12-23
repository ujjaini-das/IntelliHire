
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

from app.services.ml_predictor import calculate_token_overlap
from app.services.skill_gap_analyzer import analyze_skill_gap


DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"

SOURCE_PATH = DATA_DIR / "resume_job_pairs.csv"
SEMANTIC_PATH = DATA_DIR / "semantic_features.csv"

V3_MODEL_PATH = MODEL_DIR / "hybrid_classifier_v3.joblib"
V5_MODEL_PATH = MODEL_DIR / "hybrid_classifier_v5.joblib"

OUTPUT_CSV = DATA_DIR / "v3_v5_test_predictions_v1.csv"
OUTPUT_REPORT = DATA_DIR / "v3_v5_test_comparison_v1.txt"

V3_FEATURES = [
    "semantic_similarity",
    "token_overlap"
]

V5_FEATURES = [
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

CLASS_LABELS = {
    0: "Weak Match",
    1: "Partial Match",
    2: "Strong Match"
}


def load_test_data():
    source = pd.read_csv(SOURCE_PATH)
    semantic = pd.read_csv(SEMANTIC_PATH)

    if source["pair_id"].duplicated().any():
        raise ValueError("Duplicate pair IDs in source dataset")

    if semantic["pair_id"].duplicated().any():
        raise ValueError("Duplicate pair IDs in semantic dataset")

    test = source[source["split"] == "test"].copy()

    if len(test) != 72:
        raise ValueError(
            f"Expected 72 test records, found {len(test)}"
        )

    semantic_test = semantic[
        ["pair_id", "semantic_similarity"]
    ].copy()

    test = test.merge(
        semantic_test,
        on="pair_id",
        how="left",
        validate="one_to_one"
    )

    if test["semantic_similarity"].isna().any():
        raise ValueError(
            "Missing semantic similarity for test records"
        )

    if len(test) != 72:
        raise ValueError("Test record count changed after merging")

    train_roles = set(
        source.loc[source["split"] == "train", "role_id"]
    )

    test_roles = set(test["role_id"])

    if train_roles & test_roles:
        raise ValueError("Role leakage detected between train and test")

    return test


def generate_test_features(test):
    rows = []

    for _, row in test.iterrows():
        resume = row["resume_text"]
        job = row["job_description"]

        gap = analyze_skill_gap(resume, job)

        job_count = len(gap["job_skills"])
        matched_count = len(gap["matched_skills"])
        missing_count = len(gap["missing_skills"])

        rows.append({
            "pair_id": row["pair_id"],
            "job_id": row["job_id"],
            "role_id": row["role_id"],
            "label": int(row["label"]),
            "semantic_similarity": float(
                row["semantic_similarity"]
            ),
            "token_overlap": calculate_token_overlap(
                resume,
                job
            ),
            "skill_coverage": (
                matched_count / job_count
                if job_count else 0.0
            ),
            "matched_skill_count": matched_count,
            "missing_skill_count": missing_count,
            "job_skill_count": job_count
        })

    features = pd.DataFrame(rows)

    if features[V3_FEATURES + V5_FEATURES].isna().any().any():
        raise ValueError("Generated features contain missing values")

    return features


def evaluate_model(name, model, X, y):
    predictions = model.predict(X)

    accuracy = accuracy_score(y, predictions)
    macro_f1 = f1_score(
        y,
        predictions,
        average="macro"
    )

    report = classification_report(
        y,
        predictions,
        labels=[0, 1, 2],
        target_names=LABEL_NAMES,
        zero_division=0
    )

    matrix = confusion_matrix(
        y,
        predictions,
        labels=[0, 1, 2]
    )

    output = (
        f"{name}\n"
        f"{'-' * len(name)}\n"
        f"Accuracy: {accuracy:.4f}\n"
        f"Macro F1: {macro_f1:.4f}\n\n"
        f"Classification Report:\n{report}\n"
        f"Confusion Matrix:\n{matrix}\n"
    )

    return predictions, accuracy, macro_f1, output


def main():
    print("Loading held-out test records...")

    test = load_test_data()

    print(f"Test records: {len(test)}")
    print(f"Test roles: {sorted(test['role_id'].unique())}")
    print(
        "Class distribution:",
        test["label"].value_counts().sort_index().to_dict()
    )

    print("\nGenerating test features...")

    features = generate_test_features(test)

    y_test = features["label"]

    print("Feature generation completed")

    print("\nLoading existing models...")

    v3_model = joblib.load(V3_MODEL_PATH)
    v5_bundle = joblib.load(V5_MODEL_PATH)

    if not isinstance(v5_bundle, dict):
        raise ValueError("Unexpected V5 model format")

    if v5_bundle.get("features") != V5_FEATURES:
        raise ValueError("V5 model feature list does not match")

    v5_model = v5_bundle["model"]

    print("V3 model loaded")
    print("V5 model loaded")

    print("\nEvaluating V3...")

    v3_predictions, v3_accuracy, v3_f1, v3_report = evaluate_model(
        "Hybrid V3",
        v3_model,
        features[V3_FEATURES],
        y_test
    )

    print(v3_report)

    print("\nEvaluating V5...")

    v5_predictions, v5_accuracy, v5_f1, v5_report = evaluate_model(
        "Hybrid V5",
        v5_model,
        features[V5_FEATURES],
        y_test
    )

    print(v5_report)

    results = features[
        ["pair_id", "job_id", "role_id", "label"]
    ].copy()

    results["actual_label"] = results["label"].map(CLASS_LABELS)
    results["v3_prediction"] = v3_predictions
    results["v3_prediction_label"] = (
        results["v3_prediction"].map(CLASS_LABELS)
    )
    results["v3_correct"] = (
        results["label"] == results["v3_prediction"]
    )

    results["v5_prediction"] = v5_predictions
    results["v5_prediction_label"] = (
        results["v5_prediction"].map(CLASS_LABELS)
    )
    results["v5_correct"] = (
        results["label"] == results["v5_prediction"]
    )

    results["both_correct"] = (
        results["v3_correct"] & results["v5_correct"]
    )

    results["both_wrong"] = (
        ~results["v3_correct"] & ~results["v5_correct"]
    )

    results["models_disagree"] = (
        results["v3_prediction"] != results["v5_prediction"]
    )

    comparison = (
        "IntelliHire V3 vs V5 Held-Out Test Evaluation\n"
        "=============================================\n\n"
        "Dataset: resume_job_pairs.csv\n"
        "Evaluation split: test\n"
        f"Test records: {len(test)}\n"
        f"Test roles: {sorted(test['role_id'].unique())}\n"
        f"Class distribution: "
        f"{test['label'].value_counts().sort_index().to_dict()}\n\n"
        "Both models were evaluated on the same test records.\n"
        "Neither model was retrained during this evaluation.\n\n"
        f"{v3_report}\n"
        f"{v5_report}\n"
        "Direct Comparison\n"
        "-----------------\n"
        f"V3 accuracy: {v3_accuracy:.4f}\n"
        f"V5 accuracy: {v5_accuracy:.4f}\n"
        f"Accuracy difference (V5 - V3): "
        f"{v5_accuracy - v3_accuracy:+.4f}\n"
        f"V3 macro F1: {v3_f1:.4f}\n"
        f"V5 macro F1: {v5_f1:.4f}\n"
        f"Macro F1 difference (V5 - V3): "
        f"{v5_f1 - v3_f1:+.4f}\n\n"
        f"V3 correct: {int(results['v3_correct'].sum())}\n"
        f"V5 correct: {int(results['v5_correct'].sum())}\n"
        f"Both correct: {int(results['both_correct'].sum())}\n"
        f"Both wrong: {int(results['both_wrong'].sum())}\n"
        f"Models disagree: {int(results['models_disagree'].sum())}\n\n"
        "Note: This is a held-out synthetic benchmark. "
        "It does not establish real-world hiring performance.\n"
    )

    results.to_csv(OUTPUT_CSV, index=False)

    OUTPUT_REPORT.write_text(
        comparison,
        encoding="utf-8"
    )

    print("\n" + comparison)
    print(f"Predictions saved: {OUTPUT_CSV}")
    print(f"Comparison report saved: {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
