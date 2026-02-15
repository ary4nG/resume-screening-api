"""
Resume routes for uploading and managing resumes.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import get_current_active_user
from app.models.user import User
from app.schemas.resume import ResumeUploadResponse
from app.services.resume_service import ResumeService
from app.utils.exceptions import InvalidFileTypeError, FileTooLargeError, FileParsingError

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/upload-resume", tags=["Resume"])


@router.post("", response_model=ResumeUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    Upload a resume (PDF or DOCX).
    
    Extracts text and skills from the resume.
    
    - **file**: Resume file (PDF or DOCX, max 10MB)
    
    Returns:
    - **resume_id**: ID of the created resume
    - **extracted_skills**: List of extracted skills
    """
    try:
        resume = await ResumeService.upload_resume(db, current_user, file)
        
        return ResumeUploadResponse(
            resume_id=resume.id,
            extracted_skills=resume.extracted_skills or []
        )
    
    except InvalidFileTypeError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except FileTooLargeError as e:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=str(e)
        )
    except FileParsingError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Unexpected error uploading resume: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process resume"
        )
