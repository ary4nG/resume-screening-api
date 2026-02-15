"""
Job description model for storing job postings and required skills.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class JobDescription(Base):
    """
    Job description model for storing job postings.
    
    Attributes:
        id: Primary key
        recruiter_id: Foreign key to User (recruiter)
        title: Job title
        description: Full job description text
        required_skills: JSON array of required skills
        created_at: Creation timestamp
    """
    __tablename__ = "job_descriptions"
    
    id = Column(Integer, primary_key=True, index=True)
    recruiter_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSON, default=list)  # List of skill strings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    recruiter = relationship("User", back_populates="job_descriptions")
    match_results = relationship("MatchResult", back_populates="job", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<JobDescription(id={self.id}, title={self.title}, skills_count={len(self.required_skills or [])})>"
