# IntelliHire

An AI-powered resume intelligence and job matching platform that evaluates
candidate resumes against job descriptions using Natural Language Processing
(NLP), machine learning, semantic embeddings and skill gap analysis.

## Features

- PDF resume upload and text extraction
- Text preprocessing and normalization
- Automatic skill extraction
- Job description analysis
- TF-IDF based similarity matching
- Semantic similarity using Sentence Transformers
- Hybrid matching with weighted scoring
- Missing and matched skill identification
- Personalized skill improvement suggestions
- Interactive React dashboard
- REST API documentation using Swagger

## Tech Stack

### Frontend
- React
- Vite
- JavaScript
- CSS

### Backend
- Python
- FastAPI
- Scikit-learn
- Sentence Transformers
- PyPDF
- Uvicorn

### Testing
- Python unittest
- ESLint
- Vite production build

## How Hybrid Matching Works

IntelliHire combines three matching approaches:

| Matching Method | Weight |
|---|---:|
| Semantic Similarity | 50% |
| TF-IDF Similarity | 20% |
| Skill Matching | 30% |

Hybrid Score = (Semantic Score × 0.50) +
               (TF-IDF Score × 0.20) +
               (Skill Score × 0.30)

Semantic similarity captures contextual meaning, while TF-IDF measures
keyword similarity. Skill matching identifies required skills present
or missing in the candidate's resume.

## Project Structure

    IntelliHire/
    ├── backend/
    │   ├── app/
    │   │   ├── models/
    │   │   ├── routes/
    │   │   ├── services/
    │   │   └── main.py
    │   ├── evaluate_matcher.py
    │   ├── test_hybrid_validation.py
    │   ├── test_skill_aliases.py
    │   └── requirements.txt
    ├── frontend/
    │   ├── src/
    │   ├── public/
    │   ├── package.json
    │   └── vite.config.js
    └── README.md

## Installation

### Prerequisites

- Python 3.12
- Node.js
- npm
- Git

### Backend Setup

Navigate to the backend directory:

    cd backend

Create a virtual environment:

    python -m venv venv

Activate the environment on Windows:

    .\venv\Scripts\Activate.ps1

Install dependencies:

    pip install -r requirements.txt

Start the FastAPI server:

    python -m uvicorn app.main:app --reload --port 8001

Swagger API documentation:

http://127.0.0.1:8001/docs

### Frontend Setup

Open another terminal from the project root:

    cd frontend
    npm install
    npm run dev

Open the local URL displayed in the terminal.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | /api/resumes/parse | Extract text from a PDF resume |
| POST | /api/jobs/match | Match required skills |
| POST | /api/jobs/tfidf-match | Calculate TF-IDF similarity |
| POST | /api/jobs/semantic-match | Calculate semantic similarity |
| POST | /api/jobs/hybrid-match | Generate hybrid match scores |

## Testing

Run backend tests from the backend directory:

    python -m unittest discover -p "test_*.py"

Run the matcher evaluation:

    python evaluate_matcher.py

Run frontend checks:

    npm run lint
    npm run build

## Evaluation Results

The initial evaluation uses three example resume and job description
pairs with different levels of matching.

| Example | Hybrid Score |
|---|---:|
| Strong Match | 85.25% |
| Partial Match | 48.50% |
| Weak Match | 16.58% |

The matcher correctly ranked the three examples in the expected order.

This is a small sanity check, not a statistically validated measure
of model accuracy. Larger labeled datasets are needed for a
comprehensive evaluation.

## Limitations

- PDF parsing may not support scanned resumes without OCR.
- Skill extraction depends on a predefined skill vocabulary.
- Matching scores are estimates, not hiring decisions.
- Semantic model weights are downloaded on first use.
- Evaluation currently uses a small set of examples.

## Future Improvements

- OCR support for scanned resumes
- Expanded skill vocabulary
- Larger labeled evaluation datasets
- Resume comparison for multiple candidates
- Improved score explainability
- Cloud deployment

## Project Status

Core development and initial testing are complete.
Deployment preparation is in progress.
