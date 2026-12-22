from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    resume_text: str = Field(..., min_length=1)
    job_description: str = Field(..., min_length=1)


class SkillGapResponse(BaseModel):
    resume_skills: list[str]
    job_skills: list[str]
    matched_skills: list[str]
    missing_skills: list[str]
    additional_skills: list[str]
    skill_coverage: float


class PredictionResponse(BaseModel):
    predicted_class: int
    match_label: str
    semantic_similarity: float
    token_overlap: float
    class_probabilities: dict[str, float]
    skill_gap: SkillGapResponse