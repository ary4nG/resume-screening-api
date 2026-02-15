"""
Match schemas for resume-job matching requests and responses.
"""
from pydantic import BaseModel, Field
from typing import List


class MatchRequest(BaseModel):
    """Schema for matching request."""
    resume_id: int = Field(..., gt=0)
    job_id: int = Field(..., gt=0)
    
    class Config:
        json_schema_extra = {
            "example": {
                "resume_id": 1,
                "job_id": 1
            }
        }


class MatchResponse(BaseModel):
    """Schema for matching result response."""
    match_score: float = Field(..., ge=0, le=1)
    matched_skills: List[str]
    missing_skills: List[str]
    recommendations: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "match_score": 0.78,
                "matched_skills": ["Python", "FastAPI", "PostgreSQL"],
                "missing_skills": ["Docker", "Kubernetes"],
                "recommendations": [
                    "Learn Docker for containerization",
                    "Gain Kubernetes orchestration experience"
                ]
            }
        }


class ShortlistPredictionResponse(BaseModel):
    """Schema for shortlist prediction response."""
    shortlist_probability: float = Field(..., ge=0, le=1)
    risk_level: str
    
    class Config:
        json_schema_extra = {
            "example": {
                "shortlist_probability": 0.72,
                "risk_level": "High"
            }
        }
