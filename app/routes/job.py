"""
Job description routes.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.job import JobCreate, JobResponse
from app.services.job_service import JobService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload-job", tags=["Job"])


@router.post("", response_model=JobResponse, status_code=status.HTTP_201_CREATED)
async def upload_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Create a job description.
    
    Extracts required skills from the description.
    
    - **title**: Job title
    - **description**: Full job description text
    
    Returns:
    - **job_id**: ID of the created job
    - **required_skills**: List of extracted required skills
    """
    try:
        job = JobService.create_job(db, current_user, job_data)
        
        return JobResponse(
            job_id=job.id,
            required_skills=job.required_skills or []
        )
    
    except Exception as e:
        logger.error(f"Error creating job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create job description"
        )
