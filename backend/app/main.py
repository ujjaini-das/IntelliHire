from fastapi import FastAPI

from app.routes.resume import router as resume_router
from app.routes.job import router as job_router

app = FastAPI(
    title="IntelliHire API",
    description="AI-powered Resume Intelligence and Job Matching Platform",
    version="1.0.0"
)

app.include_router(resume_router)
app.include_router(job_router)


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