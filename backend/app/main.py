import os

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes.resume import router as resume_router
from app.routes.job import router as job_router
from app.routes.prediction import router as prediction_router

app = FastAPI(
    title="IntelliHire API",
    description="AI-powered Resume Intelligence and Job Matching Platform",
    version="1.1.0"
)

allowed_origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

frontend_url = os.getenv("FRONTEND_URL", "").strip().rstrip("/")

if frontend_url:
    allowed_origins.append(frontend_url)

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Content-Type"]
)

app.include_router(resume_router)
app.include_router(job_router)
app.include_router(prediction_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to IntelliHire API"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }