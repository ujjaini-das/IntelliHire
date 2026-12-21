# IntelliHire

### AI-Powered Resume Intelligence & Job Matching Platform

**Understand your resume. Discover skill gaps. Measure job compatibility.**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Machine Learning](https://img.shields.io/badge/ML-NLP-FF6F00?style=for-the-badge)
![Deployment](https://img.shields.io/badge/Deployment-Live-success?style=for-the-badge)

[Live Demo](https://intelli-hire-psi.vercel.app/) · [API Documentation](https://intellihire-backend-brms.onrender.com/docs) · [GitHub Repository](https://github.com/ujjaini-das/IntelliHire)

---

## Overview

Traditional keyword-based resume screening can miss candidates whose experience is relevant but described using different terminology.

IntelliHire addresses this limitation through a hybrid NLP matching engine that combines semantic embeddings, TF-IDF similarity, and technical skill analysis.

The platform processes a PDF resume and a job description to generate a match percentage, identify missing skills, and provide actionable recommendations.

## Key Features

- **Resume parsing:** Extract text from uploaded PDF resumes.
- **Job description analysis:** Process job requirements and identify relevant skills.
- **Semantic matching:** Compare contextual meaning using sentence embeddings.
- **Keyword matching:** Measure textual similarity using TF-IDF.
- **Skill gap analysis:** Identify missing technical skills.
- **Hybrid scoring:** Combine three matching methods into a single score.
- **Interactive dashboard:** Explore matching results through a React interface.
- **REST API:** Access backend functionality through documented FastAPI endpoints.

---

## System Architecture

```mermaid
flowchart TD
    A["Candidate Resume PDF"] --> C
    B["Job Description"] --> C

    subgraph Frontend["Frontend · React + Vite"]
        C["Upload & Input Interface"]
        J["Results Dashboard"]
    end

    subgraph Backend["Backend · FastAPI"]
        D["REST API"]
        E["PDF Parsing & Text Preprocessing"]
        F["Skill Extraction"]
    end

    subgraph Engine["NLP Matching Engine"]
        G["Semantic Similarity"]
        H["TF-IDF Similarity"]
        I["Skill Matching"]
        K["Hybrid Score Calculator"]
        L["Skill Gaps & Recommendations"]
    end

    C --> D
    D --> E
    E --> G
    E --> H
    E --> F
    F --> I
    G --> K
    H --> K
    I --> K
    F --> L
    K --> J
    L --> J

    classDef input fill:#E0F2FE,stroke:#0284C7,color:#0C4A6E
    classDef frontend fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef backend fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    classDef engine fill:#D1FAE5,stroke:#059669,color:#064E3B
    classDef output fill:#FEF3C7,stroke:#D97706,color:#78350F

    class A,B input
    class C frontend
    class D,E,F backend
    class G,H,I,K engine
    class J,L output
```

### Technology layers

| Layer | Technology |
|---|---|
| Presentation | React, Vite |
| API | Python, FastAPI |
| NLP | Sentence Transformers |
| Machine Learning | Scikit-learn, TF-IDF |
| Deep Learning | PyTorch |
| Document Processing | PyMuPDF |
| Deployment | Vercel, Render |

---

## Hybrid Matching Engine

The matching engine evaluates resume compatibility through three complementary methods.

```mermaid
flowchart LR
    A["Processed Resume"] --> D
    B["Processed Job Description"] --> D

    D["Hybrid Matching Engine"] --> E["Semantic Similarity · 50%"]
    D --> F["TF-IDF Similarity · 20%"]
    D --> G["Skill Matching · 30%"]

    E --> H["Weighted Aggregation"]
    F --> H
    G --> H

    H --> I["Final Match Score"]

    classDef semantic fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef keyword fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    classDef skill fill:#D1FAE5,stroke:#059669,color:#064E3B
    classDef result fill:#FEF3C7,stroke:#D97706,color:#78350F

    class E semantic
    class F keyword
    class G skill
    class H,I result
```

### Scoring methodology

| Matching method | Weight | Purpose |
|---|---:|---|
| Semantic similarity | 50% | Contextual meaning |
| TF-IDF similarity | 20% | Keyword overlap |
| Skill matching | 30% | Technical skill coverage |

**Hybrid Score = (0.50 × Semantic Score) + (0.20 × TF-IDF Score) + (0.30 × Skill Score)**

The weighted score is converted into a percentage for display in the dashboard.

---

## Evaluation Results

The matching engine was evaluated using three representative resume-to-job scenarios.

| Scenario | Hybrid score |
|---|---:|
| Strong match | 85.25% |
| Partial match | 48.50% |
| Weak match | 16.58% |

```mermaid
xychart-beta
    title "Hybrid Matching Evaluation"
    x-axis ["Strong Match", "Partial Match", "Weak Match"]
    y-axis "Match Score (%)" 0 --> 100
    bar [85.25, 48.50, 16.58]
```

**Evaluation outcome:** The engine successfully ranked the strong match above the partial and weak matches.

These results are a small-scale sanity check, not a statistically validated accuracy measurement.

---

## Project Structure

```text
IntelliHire/
├── backend/
│   ├── app/
│   │   ├── models/
│   │   ├── routes/
│   │   ├── services/
│   │   │   ├── pdf_parser.py
│   │   │   ├── text_processor.py
│   │   │   ├── skill_extractor.py
│   │   │   ├── skill_gap.py
│   │   │   ├── tfidf_matcher.py
│   │   │   ├── semantic_matcher.py
│   │   │   └── hybrid_matcher.py
│   │   └── main.py
│   ├── requirements.txt
│   └── evaluate_matcher.py
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.js
└── README.md
```

---

## Getting Started

### Prerequisites

- Python 3.12
- Node.js
- Git

### 1. Clone the repository

```bash
git clone https://github.com/ujjaini-das/IntelliHire.git
cd IntelliHire
```

### 2. Start the backend

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend: http://127.0.0.1:8000

Swagger documentation: http://127.0.0.1:8000/docs

### 3. Start the frontend

Open a new terminal from the project root.

```powershell
cd frontend
npm install
```

Create a `.env` file inside `frontend`:

```env
VITE_API_URL=http://127.0.0.1:8000
```

Start the frontend:

```bash
npm run dev
```

---

## Testing & Evaluation

### Backend tests

```bash
python -m unittest discover
```

### Matching evaluation

```bash
python evaluate_matcher.py
```

### Frontend checks

```bash
npm run lint
npm run build
```

---

## Deployment

| Service | Platform | Link |
|---|---|---|
| Frontend | Vercel | [Open Dashboard](https://intelli-hire-psi.vercel.app/) |
| Backend | Render | [Open API Docs](https://intellihire-backend-brms.onrender.com/docs) |

The backend uses CPU-only PyTorch and lazy model loading to reduce deployment resource requirements.

The free-tier backend may take some time to respond after inactivity.

---

## Future Roadmap

- [ ] Expand evaluation datasets and benchmarking
- [ ] Support DOCX resume uploads
- [ ] Add role-specific matching weights
- [ ] Improve technical skill extraction coverage
- [ ] Add downloadable analysis reports
- [ ] Implement authentication and analysis history
- [ ] Compare different embedding models

---

## Responsible Use

IntelliHire is designed as a resume analysis and decision-support tool. Match scores are similarity estimates, not definitive measures of candidate suitability. Human review remains essential in hiring decisions.

---

## Author

**[Ujjaini Das](https://github.com/ujjaini-das)**

Built with Python, Machine Learning, NLP, FastAPI, and React.

If you find this project useful, consider giving it a star.
