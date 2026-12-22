from fastapi import APIRouter, HTTPException

from app.models.prediction import (
    PredictionRequest,
    PredictionResponse
)
from app.services.ml_predictor import predict_match
from app.services.skill_gap_analyzer import analyze_skill_gap


router = APIRouter(
    prefix="/api/predictions",
    tags=["ML Predictions"]
)


@router.post("/match", response_model=PredictionResponse)
def match_prediction(request: PredictionRequest):
    try:
        prediction = predict_match(
            request.resume_text,
            request.job_description
        )

        skill_gap = analyze_skill_gap(
            request.resume_text,
            request.job_description
        )

        return {
            **prediction,
            "skill_gap": skill_gap
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    except FileNotFoundError as error:
        raise HTTPException(
            status_code=503,
            detail="Prediction model is unavailable"
        ) from error