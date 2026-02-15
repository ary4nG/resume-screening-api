"""
Matching routes for resume-job matching and predictions.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.match import MatchRequest, MatchResponse, ShortlistPredictionResponse
from app.services.resume_service import ResumeService
from app.services.job_service import JobService
from app.services.match_service import MatchService
from app.utils.exceptions import ResourceNotFoundError, MLModelError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Matching"])


@router.post("/match", response_model=MatchResponse)
async def match_resume_to_job(
    match_request: MatchRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Match a resume to a job description.
    
    Calculates match score, identifies matched and missing skills, and provides recommendations.
    
    - **resume_id**: ID of the resume
    - **job_id**: ID of the job description
    
    Returns:
    - **match_score**: Similarity score (0-1)
    - **matched_skills**: Skills present in both resume and job
    - **missing_skills**: Skills required but missing from resume
    - **recommendations**: Learning recommendations for missing skills
    """
    try:
        # Get resume and job
        resume = ResumeService.get_resume(db, match_request.resume_id)
        job = JobService.get_job(db, match_request.job_id)
        
        # Perform matching
        match_result = MatchService.match_resume_to_job(db, resume, job)
        
        return match_result
    
    except ResourceNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error matching resume to job: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to match resume to job"
        )


@router.get("/predict-shortlist/{resume_id}/{job_id}", response_model=ShortlistPredictionResponse)
async def predict_shortlist(
    resume_id: int,
    job_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Predict the probability of a candidate being shortlisted.
    
    Uses ML model to predict based on match score and other features.
    
    - **resume_id**: ID of the resume
    - **job_id**: ID of the job description
    
    Returns:
    - **shortlist_probability**: Probability (0-1) of being shortlisted
    - **risk_level**: Risk level (Low/Medium/High)
    """
    try:
        # Get resume and job
        resume = ResumeService.get_resume(db, resume_id)
        job = JobService.get_job(db, job_id)
        
        # Predict
        prediction = MatchService.predict_shortlist(db, resume, job)
        
        return prediction
    
    except ResourceNotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except MLModelError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Error predicting shortlist: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to predict shortlist probability"
        )
