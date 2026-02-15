"""
Resume-job matching using TF-IDF and cosine similarity.
"""
import logging
from typing import List, Tuple, Dict
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
from app.ml.text_processor import preprocess_for_tfidf
from app.ml.skill_extractor import get_skill_recommendations

logger = logging.getLogger(__name__)


class ResumeMatcher:
    """
    Matches resumes to job descriptions using TF-IDF and cosine similarity.
    """
    
    def __init__(self):
        """Initialize the matcher with TF-IDF vectorizer."""
        self.vectorizer = TfidfVectorizer(
            max_features=1000,
            ngram_range=(1, 2),  # Unigrams and bigrams
            min_df=1,
            stop_words='english'
        )
    
    def calculate_match_score(
        self,
        resume_text: str,
        job_description: str
    ) -> float:
        """
        Calculate match score between resume and job description.
        
        Args:
            resume_text: Resume text
            job_description: Job description text
            
        Returns:
            Match score between 0 and 1
        """
        # Preprocess texts
        resume_processed = preprocess_for_tfidf(resume_text)
        job_processed = preprocess_for_tfidf(job_description)
        
        # Vectorize
        try:
            vectors = self.vectorizer.fit_transform([resume_processed, job_processed])
            
            # Calculate cosine similarity
            similarity_matrix = cosine_similarity(vectors[0:1], vectors[1:2])
            score = float(similarity_matrix[0][0])
            
            logger.info(f"Calculated match score: {score:.4f}")
            
            return score
        except Exception as e:
            logger.error(f"Error calculating match score: {str(e)}")
            return 0.0
    
    def analyze_skills_match(
        self,
        resume_skills: List[str],
        job_skills: List[str]
    ) -> Tuple[List[str], List[str]]:
        """
        Analyze which skills match and which are missing.
        
        Args:
            resume_skills: Skills from resume
            job_skills: Required skills from job
            
        Returns:
            Tuple of (matched_skills, missing_skills)
        """
        # Normalize to lowercase for comparison
        resume_skills_lower = {skill.lower() for skill in resume_skills}
        job_skills_lower = {skill.lower() for skill in job_skills}
        
        # Find matches
        matched = list(resume_skills_lower & job_skills_lower)
        
        # Find missing
        missing = list(job_skills_lower - resume_skills_lower)
        
        logger.info(f"Matched skills: {len(matched)}, Missing skills: {len(missing)}")
        
        return matched, missing
    
    def match(
        self,
        resume_text: str,
        resume_skills: List[str],
        job_description: str,
        job_skills: List[str]
    ) -> Dict[str, any]:
        """
        Perform complete matching analysis.
        
        Args:
            resume_text: Full resume text
            resume_skills: Extracted skills from resume
            job_description: Full job description
            job_skills: Required skills from job
            
        Returns:
            Dictionary with match results
        """
        # Calculate overall match score
        match_score = self.calculate_match_score(resume_text, job_description)
        
        # Analyze skills
        matched_skills, missing_skills = self.analyze_skills_match(
            resume_skills,
            job_skills
        )
        
        # Generate recommendations
        recommendations = get_skill_recommendations(missing_skills)
        
        return {
            "match_score": round(match_score, 4),
            "matched_skills": matched_skills,
            "missing_skills": missing_skills,
            "recommendations": recommendations
        }


# Singleton instance
_matcher = None


def get_matcher() -> ResumeMatcher:
    """Get or create the global matcher instance."""
    global _matcher
    if _matcher is None:
        _matcher = ResumeMatcher()
    return _matcher
