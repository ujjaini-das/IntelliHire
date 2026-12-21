from functools import lru_cache

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


@lru_cache(maxsize=1)
def get_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


def calculate_semantic_similarity(
    resume_text: str,
    job_description: str
) -> dict:
    if not resume_text.strip() or not job_description.strip():
        raise ValueError("Resume and job description cannot be empty")

    model = get_model()

    embeddings = model.encode(
        [resume_text, job_description],
        normalize_embeddings=True
    )

    similarity = cosine_similarity(
        embeddings[0:1],
        embeddings[1:2]
    )[0][0]

    return {
        "semantic_score": round(float(similarity), 4),
        "semantic_percentage": round(float(similarity) * 100, 2)
    }