
from pprint import pprint

from app.services.experience_weighted_matcher import (
    calculate_weighted_skill_match,
)

RESUME = """
I built a project using Python.
I completed an internship where I used SQL.
I am currently learning Docker.
I have no experience with Kubernetes.
"""

JOB_DESCRIPTION = """
Required skills: Python, SQL, Docker, Kubernetes and AWS.
"""

result = calculate_weighted_skill_match(
    RESUME,
    JOB_DESCRIPTION,
)

print("IntelliHire Experience-Weighted Skill Matching")
print("=" * 55)

print("Required skills:", result["required_skills"])
print("Matched skills:", result["matched_skills"])
print("Missing skills:", result["missing_skills"])
print("Negated skills:", result["negated_skills"])
print("Learning skills:", result["learning_skills"])
print("Conflicting skills:", result["conflicting_skills"])
print("Weighted coverage:", result["weighted_coverage"])

print("\nSkill details:")
pprint(result["skill_details"])
