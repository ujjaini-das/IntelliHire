from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

RESUME = (
    "Machine learning engineer experienced in Python, "
    "pandas, NumPy, sklearn, SQL and FastAPI. "
    "Built models using PyTorch and deployed APIs using Docker."
)

JOB = (
    "We are hiring an ML engineer with Python, scikit-learn, "
    "SQL, TensorFlow, Kubernetes, Docker and MLOps experience."
)


def test_prediction_endpoint():
    response = client.post(
        "/api/predictions/match",
        json={
            "resume_text": RESUME,
            "job_description": JOB
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["predicted_class"] in [0, 1, 2]
    assert data["match_label"] in [
        "Weak Match",
        "Partial Match",
        "Strong Match"
    ]

    assert "semantic_similarity" in data
    assert "token_overlap" in data
    assert "class_probabilities" in data
    assert "skill_gap" in data

    probabilities = data["class_probabilities"]

    assert set(probabilities) == {"0", "1", "2"}
    assert abs(sum(probabilities.values()) - 1.0) < 0.001

    gap = data["skill_gap"]

    assert gap["skill_coverage"] == 62.5

    assert set(gap["matched_skills"]) == {
        "Docker",
        "Machine Learning",
        "Python",
        "SQL",
        "scikit-learn"
    }

    assert set(gap["missing_skills"]) == {
        "Kubernetes",
        "MLOps",
        "TensorFlow"
    }

    assert set(gap["additional_skills"]) == {
        "FastAPI",
        "NumPy",
        "PyTorch",
        "pandas"
    }


def test_empty_resume():
    response = client.post(
        "/api/predictions/match",
        json={
            "resume_text": "",
            "job_description": JOB
        }
    )

    assert response.status_code == 422


def test_empty_job_description():
    response = client.post(
        "/api/predictions/match",
        json={
            "resume_text": RESUME,
            "job_description": ""
        }
    )

    assert response.status_code == 422


def test_whitespace_only_resume():
    response = client.post(
        "/api/predictions/match",
        json={
            "resume_text": "   ",
            "job_description": JOB
        }
    )

    assert response.status_code == 400


def test_no_recognized_job_skills():
    response = client.post(
        "/api/predictions/match",
        json={
            "resume_text": "Python developer",
            "job_description": "We need a friendly team member."
        }
    )

    assert response.status_code == 200

    gap = response.json()["skill_gap"]

    assert gap["job_skills"] == []
    assert gap["matched_skills"] == []
    assert gap["missing_skills"] == []
    assert gap["skill_coverage"] == 0.0