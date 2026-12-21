from app.services.skill_extractor import extract_skills

resume_text = """
Experienced in JavaScript, Node.js, React,
Python, MongoDB and REST APIs.
"""

skills = extract_skills(resume_text)

print(skills)