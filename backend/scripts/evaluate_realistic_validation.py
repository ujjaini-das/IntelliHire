
from pathlib import Path

import joblib
import pandas as pd

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score
)

from app.services.ml_predictor import (
    calculate_semantic_score,
    calculate_token_overlap,
    predict_match
)

from app.services.skill_gap_analyzer import analyze_skill_gap


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODEL_DIR = BASE_DIR / "models"

DATA_PATH = DATA_DIR / "realistic_validation_v1.csv"
MODEL_PATH = MODEL_DIR / "hybrid_classifier_v5.joblib"

RESULT_PATH = DATA_DIR / "realistic_evaluation_v1.csv"
REPORT_PATH = DATA_DIR / "realistic_evaluation_report_v1.txt"

LABEL_NAMES = [
    "Weak Match",
    "Partial Match",
    "Strong Match"
]

FEATURES = [
    "semantic_similarity",
    "token_overlap",
    "skill_coverage",
    "matched_skill_count",
    "missing_skill_count",
    "job_skill_count"
]


def baseline_predict(coverage):
    if coverage <= 0:
        return 0

    if coverage >= 1:
        return 2

    return 1


def extract_features(resume_text, job_description):
    gap = analyze_skill_gap(
        resume_text,
        job_description
    )

    job_skills = gap["job_skills"]
    matched_skills = gap["matched_skills"]
    missing_skills = gap["missing_skills"]

    coverage = (
        len(matched_skills) / len(job_skills)
        if job_skills
        else 0.0
    )

    return {
        "semantic_similarity": calculate_semantic_score(
            resume_text,
            job_description
        ),
        "token_overlap": calculate_token_overlap(
            resume_text,
            job_description
        ),
        "skill_coverage": coverage,
        "matched_skill_count": len(matched_skills),
        "missing_skill_count": len(missing_skills),
        "job_skill_count": len(job_skills)
    }


def evaluate_model(name, actual, predicted):
    accuracy = accuracy_score(actual, predicted)

    macro_f1 = f1_score(
        actual,
        predicted,
        labels=[0, 1, 2],
        average="macro",
        zero_division=0
    )

    report = classification_report(
        actual,
        predicted,
        labels=[0, 1, 2],
        target_names=LABEL_NAMES,
        zero_division=0
    )

    matrix = confusion_matrix(
        actual,
        predicted,
        labels=[0, 1, 2]
    )

    return (
        f"{name}\n"
        f"{'=' * 40}\n"
        f"Accuracy: {accuracy:.4f}\n"
        f"Macro F1: {macro_f1:.4f}\n\n"
        f"{report}\n"
        f"Confusion Matrix:\n{matrix}\n"
    )


def main():
    data = pd.read_csv(DATA_PATH)

    required_columns = [
        "id",
        "role",
        "resume_text",
        "job_description",
        "label",
        "label_reason"
    ]

    missing_columns = set(required_columns) - set(data.columns)

    if missing_columns:
        raise ValueError(
            f"Missing columns: {sorted(missing_columns)}"
        )

    if data.empty:
        raise ValueError("Challenge dataset is empty")

    if data[required_columns].isna().any().any():
        raise ValueError("Missing values in challenge dataset")

    if data["id"].duplicated().any():
        raise ValueError("Duplicate example IDs found")

    if not data["label"].isin([0, 1, 2]).all():
        raise ValueError("Invalid class labels")

    saved = joblib.load(MODEL_PATH)

    model = saved["model"]
    features = saved["features"]

    if features != FEATURES:
        raise ValueError(
            f"Unexpected V5 feature order: {features}"
        )

    rows = []

    for _, row in data.iterrows():
        resume = row["resume_text"]
        job = row["job_description"]

        feature_values = extract_features(resume, job)

        if feature_values["job_skill_count"] == 0:
            print(f"Warning: No job skills in {row['id']}")

        feature_frame = pd.DataFrame(
            [feature_values],
            columns=features
        )

        baseline = baseline_predict(
            feature_values["skill_coverage"]
        )

        v3_result = predict_match(resume, job)

        v5_prediction = int(
            model.predict(feature_frame)[0]
        )

        rows.append({
            **row.to_dict(),
            **feature_values,
            "baseline_prediction": baseline,
            "v3_prediction": v3_result["predicted_class"],
            "v5_prediction": v5_prediction
        })

    results = pd.DataFrame(rows)

    prediction_columns = [
        "baseline_prediction",
        "v3_prediction",
        "v5_prediction"
    ]

    report_parts = [
        "IntelliHire Realistic Challenge Evaluation V1\n"
        f"Examples: {len(results)}\n"
        f"Roles: {results['role'].nunique()}\n"
        "Dataset: Synthetic challenge set\n"
    ]

    for name, column in [
        ("Rule-based baseline", "baseline_prediction"),
        ("V3 hybrid classifier", "v3_prediction"),
        ("V5 hybrid classifier", "v5_prediction")
    ]:
        report_parts.append(
            evaluate_model(
                name,
                results["label"],
                results[column]
            )
        )

        results[f"{column}_correct"] = (
            results[column] == results["label"]
        )

    results["model_disagreement"] = (
        results[prediction_columns].nunique(axis=1) > 1
    )

    results["any_model_incorrect"] = (
        results[prediction_columns]
        .ne(results["label"], axis=0)
        .any(axis=1)
    )

    disagreements = results[
        results["model_disagreement"]
    ]

    errors = results[
        results["any_model_incorrect"]
    ]

    display_columns = [
        "id",
        "role",
        "label",
        "baseline_prediction",
        "v3_prediction",
        "v5_prediction",
        "label_reason"
    ]

    report_parts.append(
        f"Model disagreements: {len(disagreements)}\n"
        f"Examples with any incorrect prediction: {len(errors)}\n"
    )

    if not errors.empty:
        report_parts.append(
            "Incorrect predictions:\n"
            + errors[display_columns].to_string(index=False)
        )

    output = "\n".join(report_parts)

    results.to_csv(
        RESULT_PATH,
        index=False,
        encoding="utf-8"
    )

    REPORT_PATH.write_text(
        output,
        encoding="utf-8"
    )

    print(output)
    print(f"\nDetailed results saved: {RESULT_PATH}")
    print(f"Report saved: {REPORT_PATH}")


if __name__ == "__main__":
    main()
