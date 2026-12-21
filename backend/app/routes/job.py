from fastapi import APIRouter, HTTPException

from app.models.job import JobMatchRequest
from app.models.tfidf import TfidfMatchRequest
from app.models.hybrid import HybridMatchRequest
from app.services.job_processor import process_job_description
from app.services.skill_gap import calculate_skill_gap
from app.services.tfidf_matcher import calculate_tfidf_similarity
from app.services.semantic_matcher import calculate_semantic_similarity
from app.services.hybrid_matcher import calculate_hybrid_match

router = APIRouter(prefix="/api/jobs", tags=["Jobs"])


@router.post("/match")
def match_job(request: JobMatchRequest):
    if not request.job_description.strip():
        raise HTTPException(
            status_code=400,
            detail="Job description cannot be blank"
        )

    if not any(skill.strip() for skill in request.candidate_skills):
        raise HTTPException(
            status_code=400,
            detail="Candidate skills cannot be blank"
        )

    job = process_job_description(request.job_description)

    if not job["required_skills"]:
        raise HTTPException(
            status_code=400,
            detail="No recognized technical skills found in job description"
        )

    gap = calculate_skill_gap(
        request.candidate_skills,
        job["required_skills"]
    )

    return {
        "status": "success",
        "required_skills": job["required_skills"],
        **gap
    }


@router.post("/tfidf-match")
def tfidf_match(request: TfidfMatchRequest):
    try:
        result = calculate_tfidf_similarity(
            request.resume_text,
            request.job_description
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "status": "success",
        **result
    }


@router.post("/semantic-match")
def semantic_match(request: TfidfMatchRequest):
    try:
        result = calculate_semantic_similarity(
            request.resume_text,
            request.job_description
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "status": "success",
        **result
    }


@router.post("/hybrid-match")
def hybrid_match(request: HybridMatchRequest):
    try:
        result = calculate_hybrid_match(
            request.resume_text,
            request.job_description
        )
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    return {
        "status": "success",
        **result
    }