from app.services.semantic_matcher import calculate_semantic_similarity

resume = "I have experience building backend web services using Python."

job = "We are looking for a developer skilled in creating REST APIs."

result = calculate_semantic_similarity(resume, job)

print("Semantic score:", result["semantic_score"])
print("Semantic percentage:", result["semantic_percentage"])