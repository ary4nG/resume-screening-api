"""
Resume processing service.
"""
import logging
import os
import shutil
from datetime import datetime
from fastapi import UploadFile
from sqlalchemy.orm import Session
from app.models.resume import Resume
from app.models.user import User
from app.utils.file_parser import validate_file, parse_file
from app.utils.exceptions import ResourceNotFoundError
from app.ml.skill_extractor import extract_skills

logger = logging.getLogger(__name__)

# Upload directory
UPLOAD_DIR = "uploads/resumes"
os.makedirs(UPLOAD_DIR, exist_ok=True)


class ResumeService:
    """Service for resume operations."""
    
    @staticmethod
    async def upload_resume(db: Session, user: User, file: UploadFile) -> Resume:
        """
        Upload and process a resume.
        
        Args:
            db: Database session
            user: User uploading resume
            file: Uploaded file
            
        Returns:
            Created resume record
        """
        # Validate file
        file_content = await file.read()
        validate_file(file.filename, len(file_content))
        
        # Save file to disk
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{user.id}_{timestamp}_{file.filename}"
        file_path = os.path.join(UPLOAD_DIR, filename)
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        logger.info(f"Saved file to {file_path}")
        
        try:
            # Parse file
            text = parse_file(file_path)
            
            # Extract skills
            skills = extract_skills(text)
            
            # Create resume record
            resume = Resume(
                user_id=user.id,
                file_path=file_path,
                original_text=text,
                extracted_skills=skills
            )
            
            db.add(resume)
            db.commit()
            db.refresh(resume)
            
            logger.info(f"Created resume {resume.id} for user {user.id}")
            
            return resume
            
        except Exception as e:
            # Clean up file if processing fails
            if os.path.exists(file_path):
                os.remove(file_path)
            raise e
    
    @staticmethod
    def get_resume(db: Session, resume_id: int) -> Resume:
        """
        Get resume by ID.
        
        Args:
            db: Database session
            resume_id: Resume ID
            
        Returns:
            Resume
            
        Raises:
            ResourceNotFoundError: If resume not found
        """
        resume = db.query(Resume).filter(Resume.id == resume_id).first()
        if not resume:
            raise ResourceNotFoundError(f"Resume {resume_id} not found")
        return resume
    
    @staticmethod
    def get_user_resumes(db: Session, user_id: int):
        """
        Get all resumes for a user.
        
        Args:
            db: Database session
            user_id: User ID
            
        Returns:
            List of resumes
        """
        return db.query(Resume).filter(Resume.user_id == user_id).all()
