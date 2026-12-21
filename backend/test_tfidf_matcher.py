from app.services.tfidf_matcher import calculate_tfidf_similarity

resume_text = """
Experienced backend developer with skills in Python,
FastAPI, SQL, Docker and REST APIs.
"""

job_description = """
We are hiring a backend developer with experience in
Python, FastAPI, SQL and Docker.
"""

result = calculate_tfidf_similarity(
    resume_text,
    job_description
)

print("Similarity score:", result["similarity_score"])
print("Similarity percentage:", result["similarity_percentage"])
