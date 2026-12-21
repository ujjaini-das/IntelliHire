from app.services.tfidf_matcher import calculate_tfidf_similarity
from app.services.semantic_matcher import calculate_semantic_similarity

resume = "I have experience building backend web services using Python."

job = "We need a graphic designer experienced in typography and branding."

tfidf = calculate_tfidf_similarity(resume, job)
semantic = calculate_semantic_similarity(resume, job)

print("TF-IDF similarity:", tfidf["similarity_percentage"], "%")
print("Semantic similarity:", semantic["semantic_percentage"], "%")