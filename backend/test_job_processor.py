from app.services.job_processor import process_job_description

description = """
We are hiring a backend developer with experience in
Python, FastAPI, SQL, Docker and Git.
"""

result = process_job_description(description)

print(result)