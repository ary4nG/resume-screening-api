"""
Resume model for storing parsed resume data and extracted skills.
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Resume(Base):
    """
    Resume model for storing uploaded resumes and extracted data.
    
    Attributes:
        id: Primary key
        user_id: Foreign key to User
        file_path: Path to stored resume file
        original_text: Extracted text from resume
        extracted_skills: JSON array of extracted skills
        created_at: Upload timestamp
    """
    __tablename__ = "resumes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    file_path = Column(String, nullable=False)
    original_text = Column(Text, nullable=False)
    extracted_skills = Column(JSON, default=list)  # List of skill strings
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    user = relationship("User", back_populates="resumes")
    match_results = relationship("MatchResult", back_populates="resume", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Resume(id={self.id}, user_id={self.user_id}, skills_count={len(self.extracted_skills or [])})>"
