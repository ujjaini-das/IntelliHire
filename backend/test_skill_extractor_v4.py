
from app.services.skill_extractor import extract_skills

examples = {
    "Mobile": "Kotlin, Android and Firebase",
    "Design": "Figma, prototyping and usability testing",
    "Java": "Java, Spring Boot and PostgreSQL",
    "ML": "Python, scikit-learn and model evaluation",
    "Testing": "Selenium, Python and pytest",
    "Data": "Spark, Python and Airflow",
    "Aliases": "SpringBoot, Apache Spark and Apache Airflow"
}

for role, text in examples.items():
    print(f"{role}: {extract_skills(text)}")
