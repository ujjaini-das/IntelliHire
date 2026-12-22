from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from app.services.semantic_matcher import get_model


BASE_DIR = Path(__file__).resolve().parent.parent.parent

MODEL_PATH = BASE_DIR / "models" / "hybrid_classifier_v3.joblib"

FEATURES = [
    "semantic_similarity",
    "token_overlap"
]

CLASS_LABELS = {
    0: "Weak Match",
    1: "Partial Match",
    2: "Strong Match"
}


@lru_cache(maxsize=1)
def get_classifier():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "Hybrid V3 classifier model not found"
        )

    return joblib.load(MODEL_PATH)


@lru_cache(maxsize=1)
def get_analyzer():
    return TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2)
    ).build_analyzer()


def calculate_token_overlap(
    resume_text: str,
    job_description: str
) -> float:
    analyzer = get_analyzer()

    resume_tokens = set(analyzer(resume_text))
    job_tokens = set(analyzer(job_description))

    union = resume_tokens | job_tokens

    if not union:
        return 0.0

    return len(resume_tokens & job_tokens) / len(union)


def calculate_semantic_score(
    resume_text: str,
    job_description: str
) -> float:
    model = get_model()

    embeddings = model.encode(
        [resume_text, job_description],
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    similarity = (embeddings[0] * embeddings[1]).sum()

    return round(float(similarity), 6)


def predict_match(
    resume_text: str,
    job_description: str
) -> dict:
    if not resume_text.strip() or not job_description.strip():
        raise ValueError(
            "Resume and job description cannot be empty"
        )

    classifier = get_classifier()

    semantic_score = calculate_semantic_score(
        resume_text,
        job_description
    )

    overlap_score = calculate_token_overlap(
        resume_text,
        job_description
    )

    features = pd.DataFrame([{
        "semantic_similarity": semantic_score,
        "token_overlap": overlap_score
    }], columns=FEATURES)

    predicted_class = int(
        classifier.predict(features)[0]
    )

    probabilities = classifier.predict_proba(features)[0]

    class_probabilities = {
        str(int(label)): round(float(probability), 4)
        for label, probability in zip(
            classifier.classes_,
            probabilities
        )
    }

    return {
        "predicted_class": predicted_class,
        "match_label": CLASS_LABELS[predicted_class],
        "semantic_similarity": semantic_score,
        "token_overlap": round(overlap_score, 6),
        "class_probabilities": class_probabilities
    }