from pydantic import BaseModel, Field


class JobMatchRequest(BaseModel):
    candidate_skills: list[str] = Field(min_length=1)
    job_description: str = Field(min_length=1)