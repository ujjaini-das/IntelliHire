import json

from app.services.hybrid_matcher import calculate_hybrid_match

resume = (
    "I have experience with Python, SQL, FastAPI, "
    "and machine learning. I have built REST APIs."
)

job = (
    "We are looking for a developer with Python, SQL, "
    "FastAPI, Docker and machine learning skills."
)

result = calculate_hybrid_match(resume, job)

print(json.dumps(result, indent=4))