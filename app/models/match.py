"""
Match result model for storing resume-job matching results.
"""
from sqlalchemy import Column, Integer, Float, DateTime, ForeignKey, JSON, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class MatchResult(Base):
    """
    Match result model for storing resume-job matching analysis.
    
    Attributes:
        id: Primary key
        resume_id: Foreign key to Resume
        job_id: Foreign key to JobDescription
        match_score: Cosine similarity score (0-1)
        matched_skills: JSON array of matched skills
        missing_skills: JSON array of missing skills
        recommendations: JSON array of recommendation strings
        shortlist_probability: ML prediction probability (0-1)
        created_at: Matching timestamp
    """
    __tablename__ = "match_results"
    
    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False)
    job_id = Column(Integer, ForeignKey("job_descriptions.id", ondelete="CASCADE"), nullable=False)
    match_score = Column(Float, nullable=False)
    matched_skills = Column(JSON, default=list)
    missing_skills = Column(JSON, default=list)
    recommendations = Column(JSON, default=list)
    shortlist_probability = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    resume = relationship("Resume", back_populates="match_results")
    job = relationship("JobDescription", back_populates="match_results")
    
    # Composite index for efficient lookups
    __table_args__ = (
        Index('ix_match_resume_job', 'resume_id', 'job_id'),
    )
    
    def __repr__(self):
        return f"<MatchResult(id={self.id}, match_score={self.match_score:.2f}, shortlist_prob={self.shortlist_probability})>"
