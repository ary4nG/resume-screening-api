"""
Pydantic schemas package.
Exports all schemas for request/response validation.
"""
from app.schemas.auth import (
    UserCreate,
    UserResponse,
    Token,
    LoginRequest,
)
from app.schemas.resume import (
    ResumeUploadResponse,
    ResumeResponse,
)
from app.schemas.job import (
    JobCreate,
    JobResponse,
)
from app.schemas.match import (
    MatchRequest,
    MatchResponse,
    ShortlistPredictionResponse,
)

__all__ = [
    "UserCreate",
    "UserResponse",
    "Token",
    "LoginRequest",
    "ResumeUploadResponse",
    "ResumeResponse",
    "JobCreate",
    "JobResponse",
    "MatchRequest",
    "MatchResponse",
    "ShortlistPredictionResponse",
]
