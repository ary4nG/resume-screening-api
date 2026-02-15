"""
Matching service for resume-job matching and predictions.
"""
import logging
from sqlalchemy.orm import Session
from app.models.match import MatchResult
from app.models.resume import Resume
from app.models.job import JobDescription
from app.schemas.match import MatchResponse, ShortlistPredictionResponse
from app.utils.exceptions import ResourceNotFoundError
from app.ml.matcher import get_matcher
from app.ml.predictor import get_predictor

logger = logging.getLogger(__name__)


class MatchService:
    """Service for matching operations."""
    
    @staticmethod
    def match_resume_to_job(
        db: Session,
        resume: Resume,
        job: JobDescription
    ) -> MatchResponse:
        """
        Match a resume to a job description.
        
        Args:
            db: Database session
            resume: Resume to match
            job: Job description to match against
            
        Returns:
            Match response with score and analysis
        """
        # Get matcher
        matcher = get_matcher()
        
        # Perform matching
        match_result = matcher.match(
            resume_text=resume.original_text,
            resume_skills=resume.extracted_skills or [],
            job_description=job.description,
            job_skills=job.required_skills or []
        )
        
        # Save match result to database
        match_record = MatchResult(
            resume_id=resume.id,
            job_id=job.id,
            match_score=match_result["match_score"],
            matched_skills=match_result["matched_skills"],
            missing_skills=match_result["missing_skills"],
            recommendations=match_result["recommendations"]
        )
        
        db.add(match_record)
        db.commit()
        db.refresh(match_record)
        
        logger.info(f"Created match result {match_record.id} for resume {resume.id} and job {job.id}")
        
        return MatchResponse(**match_result)
    
    @staticmethod
    def predict_shortlist(
        db: Session,
        resume: Resume,
        job: JobDescription
    ) -> ShortlistPredictionResponse:
        """
        Predict shortlisting probability.
        
        Args:
            db: Database session
            resume: Resume
            job: Job description
            
        Returns:
            Shortlist prediction
        """
        # Get or create match result
        match_record = db.query(MatchResult).filter(
            MatchResult.resume_id == resume.id,
            MatchResult.job_id == job.id
        ).first()
        
        if not match_record:
            # Create match first
            matcher = get_matcher()
            match_result = matcher.match(
                resume_text=resume.original_text,
                resume_skills=resume.extracted_skills or [],
                job_description=job.description,
                job_skills=job.required_skills or []
            )
            
            match_record = MatchResult(
                resume_id=resume.id,
                job_id=job.id,
                match_score=match_result["match_score"],
                matched_skills=match_result["matched_skills"],
                missing_skills=match_result["missing_skills"],
                recommendations=match_result["recommendations"]
            )
            
            db.add(match_record)
        
        # Get predictor
        predictor = get_predictor()
        
        # Predict
        prediction = predictor.predict(
            match_score=match_record.match_score,
            matched_skills=match_record.matched_skills or [],
            missing_skills=match_record.missing_skills or [],
            resume_text=resume.original_text,
            job_description=job.description
        )
        
        # Update match record with prediction
        match_record.shortlist_probability = prediction["shortlist_probability"]
        db.commit()
        
        logger.info(f"Predicted shortlist probability: {prediction['shortlist_probability']:.4f}")
        
        return ShortlistPredictionResponse(**prediction)
    
    @staticmethod
    def get_match_result(db: Session, resume_id: int, job_id: int) -> MatchResult:
        """
        Get existing match result.
        
        Args:
            db: Database session
            resume_id: Resume ID
            job_id: Job ID
            
        Returns:
            Match result or None
        """
        return db.query(MatchResult).filter(
            MatchResult.resume_id == resume_id,
            MatchResult.job_id == job_id
        ).first()
