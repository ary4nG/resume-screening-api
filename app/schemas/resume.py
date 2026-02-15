"""
Resume schemas for upload and response validation.
"""
from pydantic import BaseModel
from datetime import datetime
from typing import List


class ResumeUploadResponse(BaseModel):
    """Schema for resume upload response."""
    resume_id: int
    extracted_skills: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "resume_id": 1,
                "extracted_skills": ["Python", "FastAPI", "PostgreSQL", "Machine Learning"]
            }
        }


class ResumeResponse(BaseModel):
    """Schema for detailed resume response."""
    id: int
    user_id: int
    extracted_skills: List[str]
    created_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "user_id": 1,
                "extracted_skills": ["Python", "FastAPI", "PostgreSQL"],
                "created_at": "2024-01-01T12:00:00Z"
            }
        }
