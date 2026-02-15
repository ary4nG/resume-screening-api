"""
Job description service.
"""
import logging
from sqlalchemy.orm import Session
from app.models.job import JobDescription
from app.models.user import User
from app.schemas.job import JobCreate
from app.utils.exceptions import ResourceNotFoundError
from app.ml.skill_extractor import extract_skills

logger = logging.getLogger(__name__)


class JobService:
    """Service for job description operations."""
    
    @staticmethod
    def create_job(db: Session, user: User, job_data: JobCreate) -> JobDescription:
        """
        Create a job description.
        
        Args:
            db: Database session
            user: User creating job (recruiter)
            job_data: Job creation data
            
        Returns:
            Created job description
        """
        # Extract required skills from description
        skills = extract_skills(job_data.description)
        
        # Create job
        job = JobDescription(
            recruiter_id=user.id,
            title=job_data.title,
            description=job_data.description,
            required_skills=skills
        )
        
        db.add(job)
        db.commit()
        db.refresh(job)
        
        logger.info(f"Created job {job.id}: {job.title}")
        
        return job
    
    @staticmethod
    def get_job(db: Session, job_id: int) -> JobDescription:
        """
        Get job description by ID.
        
        Args:
            db: Database session
            job_id: Job ID
            
        Returns:
            Job description
            
        Raises:
            ResourceNotFoundError: If job not found
        """
        job = db.query(JobDescription).filter(JobDescription.id == job_id).first()
        if not job:
            raise ResourceNotFoundError(f"Job {job_id} not found")
        return job
    
    @staticmethod
    def get_recruiter_jobs(db: Session, recruiter_id: int):
        """
        Get all jobs for a recruiter.
        
        Args:
            db: Database session
            recruiter_id: Recruiter ID
            
        Returns:
            List of job descriptions
        """
        return db.query(JobDescription).filter(JobDescription.recruiter_id == recruiter_id).all()
