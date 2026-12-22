# Skill Gap Analysis

IntelliHire combines a trained ML classifier with a
dictionary-based skill extraction and gap analysis service.

## Features

- Extracts recognized technical skills from resumes and job descriptions.
- Normalizes aliases such as sklearn and scikit-learn.
- Identifies matched, missing and additional skills.
- Calculates recognized job-skill coverage.
- Returns skill analysis alongside ML predictions.

## API Endpoint

POST /api/predictions/match

### Request

```json
{
  "resume_text": "Python developer with SQL and Docker experience.",
  "job_description": "Looking for Python, SQL and Kubernetes skills."
}
```

### Skill Gap Response

```json
{
  "resume_skills": ["Docker", "Python", "SQL"],
  "job_skills": ["Kubernetes", "Python", "SQL"],
  "matched_skills": ["Python", "SQL"],
  "missing_skills": ["Kubernetes"],
  "additional_skills": ["Docker"],
  "skill_coverage": 66.67
}
```

The skill gap response is returned under the `skill_gap`
field alongside the ML prediction.

## Coverage Calculation

Coverage = (Matched skills / Recognized job skills) × 100

When no job skills are recognized, coverage is returned as 0.0.

## Automated Testing

Run:

python -m pytest tests/test_prediction_api.py -v

Result: 5 tests passed.

## Limitations

- Skill extraction uses a predefined dictionary.
- Unrecognized skills are not included in coverage.
- The service does not assess proficiency or years of experience.
- Skill coverage is separate from the ML classifier probability.
- The classifier was evaluated on synthetic data.