"""
Job description schemas for creation and response validation.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import List


class JobCreate(BaseModel):
    """Schema for job description creation."""
    title: str = Field(..., min_length=1, max_length=200)
    description: str = Field(..., min_length=10)
    
    class Config:
        json_schema_extra = {
            "example": {
                "title": "Senior Backend Engineer",
                "description": "We are looking for an experienced backend engineer with Python, FastAPI, and PostgreSQL skills..."
            }
        }


class JobResponse(BaseModel):
    """Schema for job description response."""
    job_id: int
    required_skills: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "job_id": 1,
                "required_skills": ["Python", "FastAPI", "PostgreSQL", "Docker"]
            }
        }


class JobDetailResponse(BaseModel):
    """Schema for detailed job description."""
    id: int
    recruiter_id: int
    title: str
    description: str
    required_skills: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
