from app.services.skill_extractor import extract_skills

resume = """
Machine learning engineer experienced in Python,
pandas, NumPy, sklearn, SQL and FastAPI.
Built models using PyTorch and deployed APIs using Docker.
"""

job_description = """
We are hiring an ML engineer with Python, scikit-learn,
SQL, TensorFlow, Kubernetes, Docker and MLOps experience.
"""

resume_skills = extract_skills(resume)
job_skills = extract_skills(job_description)

print("Resume skills:", resume_skills)
print("Job skills:", job_skills)