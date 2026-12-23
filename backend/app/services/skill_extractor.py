
import re

SKILL_ALIASES = {
    "Python": ["python"],
    "Java": ["java"],
    "JavaScript": ["javascript", "js"],
    "TypeScript": ["typescript"],
    "C++": ["c++"],
    "C#": ["c#"],
    "R": ["r"],
    "SQL": ["sql"],
    "MySQL": ["mysql"],
    "PostgreSQL": ["postgresql", "postgres"],
    "MongoDB": ["mongodb", "mongo db"],
    "Redis": ["redis"],
    "React": ["react", "react.js", "reactjs"],
    "Node.js": ["node.js", "nodejs", "node js"],
    "Express.js": ["express.js", "expressjs"],
    "FastAPI": ["fastapi"],
    "Django": ["django"],
    "Flask": ["flask"],
    "REST API": ["rest api", "rest apis", "restful api", "restful apis"],
    "Machine Learning": ["machine learning", "ml"],
    "Deep Learning": ["deep learning"],
    "Natural Language Processing": ["natural language processing", "nlp"],
    "Computer Vision": ["computer vision"],
    "Data Analysis": ["data analysis", "data analytics"],
    "Data Science": ["data science"],
    "Business Analysis": [
        "business analysis",
        "business data analysis",
        "analyzing business data",
        "analyzing business requirements",
        "analyzed business data",
        "analyzed business requirements",
    ],
    "pandas": ["pandas"],
    "NumPy": ["numpy"],
    "scikit-learn": ["scikit-learn", "scikit learn", "sklearn"],
    "PyTorch": ["pytorch"],
    "TensorFlow": ["tensorflow"],
    "Keras": ["keras"],
    "Hugging Face": ["hugging face", "huggingface"],
    "Transformers": ["transformers"],
    "LLM": ["llm", "llms", "large language models"],
    "MLOps": ["mlops"],
    "Model Deployment": [
        "model deployment",
        "model deployments",
        "deployment of models",
        "deploying models",
        "deployed models",
        "deploy models",
        "deploying a model",
        "deployed a model",
        "deploying a machine learning model",
        "deployed a machine learning model",
    ],
    "Docker": ["docker"],
    "Kubernetes": ["kubernetes", "k8s"],
    "AWS": ["aws", "amazon web services"],
    "Azure": ["azure", "microsoft azure"],
    "GCP": ["gcp", "google cloud"],
    "Git": ["git"],
    "Linux": ["linux"],
    "Apache Spark": ["apache spark", "pyspark", "spark"],
    "Kafka": ["kafka", "apache kafka"],
    "Power BI": ["power bi"],
    "Tableau": ["tableau"],
    "Excel": ["excel"],
    "HTML": ["html"],
    "CSS": ["css"],
    "Tailwind CSS": ["tailwind css", "tailwind"],
    "Web Interface Implementation": [
        "web interface implementation",
        "interactive web interfaces",
        "building web interfaces",
        "developing web interfaces",
        "web interfaces",
    ],
    "GraphQL": ["graphql"],
    "System Design": ["system design"],
    "Data Structures": ["data structures"],
    "Algorithms": ["algorithms"],
    "Kotlin": ["kotlin"],
    "Android": ["android"],
    "Firebase": ["firebase"],
    "Figma": ["figma"],
    "Prototyping": ["prototyping", "prototype design"],
    "Usability Testing": ["usability testing", "usability tests"],
    "Spring Boot": ["spring boot", "springboot"],
    "Model Evaluation": ["model evaluation"],
    "Selenium": ["selenium", "selenium webdriver"],
    "pytest": ["pytest"],
    "Airflow": ["airflow", "apache airflow"],
}

SKILL_PATTERNS = {
    skill: [
        re.compile(
            r"(?<![\w+#])" + re.escape(alias) + r"(?![\w+#])",
            re.IGNORECASE,
        )
        for alias in aliases
    ]
    for skill, aliases in SKILL_ALIASES.items()
}


def extract_skills(text: str) -> list[str]:
    if not isinstance(text, str) or not text.strip():
        return []

    return sorted(
        skill
        for skill, patterns in SKILL_PATTERNS.items()
        if any(pattern.search(text) for pattern in patterns)
    )
