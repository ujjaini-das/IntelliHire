from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.text_processor import preprocess_text


def calculate_tfidf_similarity(
    resume_text: str,
    job_description: str
) -> dict:
    resume = preprocess_text(resume_text)
    job = preprocess_text(job_description)

    if not resume or not job:
        raise ValueError("Resume and job description cannot be empty")

    vectorizer = TfidfVectorizer(
        lowercase=True,
        stop_words="english",
        ngram_range=(1, 2)
    )

    vectors = vectorizer.fit_transform([resume, job])

    similarity = cosine_similarity(
        vectors[0:1],
        vectors[1:2]
    )[0][0]

    return {
        "similarity_score": round(float(similarity), 4),
        "similarity_percentage": round(float(similarity) * 100, 2)
    }