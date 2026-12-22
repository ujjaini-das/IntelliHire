from app.services.skill_gap_analyzer import analyze_skill_gap

resume = """
Machine learning engineer experienced in Python,
pandas, NumPy, sklearn, SQL and FastAPI.
Built models using PyTorch and deployed APIs using Docker.
"""

job_description = """
We are hiring an ML engineer with Python, scikit-learn,
SQL, TensorFlow, Kubernetes, Docker and MLOps experience.
"""

result = analyze_skill_gap(resume, job_description)

for key, value in result.items():
    print(f"{key}: {value}")