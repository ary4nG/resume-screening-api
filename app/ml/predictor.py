"""
ML model for predicting shortlisting probability.
"""
import logging
import os
import joblib
import numpy as np
from typing import Dict
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from app.utils.exceptions import MLModelError

logger = logging.getLogger(__name__)

# Path to saved model
MODEL_PATH = os.path.join(os.path.dirname(__file__), "models", "shortlist_model.pkl")


class ShortlistPredictor:
    """
    Predicts the probability of a candidate being shortlisted.
    """
    
    def __init__(self):
        """Initialize predictor and load model if available."""
        self.model = None
        self.load_model()
    
    def load_model(self):
        """Load saved model from disk."""
        if os.path.exists(MODEL_PATH):
            try:
                self.model = joblib.load(MODEL_PATH)
                logger.info(f"Loaded model from {MODEL_PATH}")
            except Exception as e:
                logger.error(f"Error loading model: {str(e)}")
                self.model = None
        else:
            logger.warning(f"Model not found at {MODEL_PATH}. Will train on first use.")
            self.train_initial_model()
    
    def train_initial_model(self):
        """
        Train initial model with synthetic data.
        In production, this should be trained on real labeled data.
        """
        logger.info("Training initial model with synthetic data")
        
        # Generate synthetic training data
        # Features: [match_score, num_matched_skills, num_missing_skills, resume_length, job_length]
        np.random.seed(42)
        n_samples = 1000
        
        X = []
        y = []
        
        for _ in range(n_samples):
            match_score = np.random.uniform(0, 1)
            num_matched = np.random.randint(0, 20)
            num_missing = np.random.randint(0, 15)
            resume_len = np.random.randint(500, 5000)
            job_len = np.random.randint(200, 2000)
            
            features = [match_score, num_matched, num_missing, resume_len / 1000, job_len / 1000]
            X.append(features)
            
            # Synthetic label logic: higher match score and more matched skills = higher chance
            shortlist_prob = (match_score * 0.6 + (num_matched / 20) * 0.3 - (num_missing / 15) * 0.1)
            shortlisted = 1 if shortlist_prob > 0.5 else 0
            y.append(shortlisted)
        
        X = np.array(X)
        y = np.array(y)
        
        # Train model
        self.model = RandomForestClassifier(
            n_estimators=100,
            max_depth=10,
            random_state=42,
            class_weight='balanced'
        )
        
        self.model.fit(X, y)
        
        # Cross-validation
        scores = cross_val_score(self.model, X, y, cv=5, scoring='accuracy')
        logger.info(f"Cross-validation accuracy: {scores.mean():.4f} (+/- {scores.std():.4f})")
        
        # Save model
        self.save_model()
    
    def save_model(self):
        """Save model to disk."""
        try:
            os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
            joblib.dump(self.model, MODEL_PATH)
            logger.info(f"Saved model to {MODEL_PATH}")
        except Exception as e:
            logger.error(f"Error saving model: {str(e)}")
    
    def extract_features(
        self,
        match_score: float,
        matched_skills: list,
        missing_skills: list,
        resume_text: str,
        job_description: str
    ) -> np.ndarray:
        """
        Extract features for prediction.
        
        Args:
            match_score: Cosine similarity score
            matched_skills: List of matched skills
            missing_skills: List of missing skills
            resume_text: Resume text
            job_description: Job description text
            
        Returns:
            Feature array
        """
        features = [
            match_score,
            len(matched_skills),
            len(missing_skills),
            len(resume_text.split()) / 1000,  # Normalize word count
            len(job_description.split()) / 1000
        ]
        
        return np.array([features])
    
    def predict(
        self,
        match_score: float,
        matched_skills: list,
        missing_skills: list,
        resume_text: str = "",
        job_description: str = ""
    ) -> Dict[str, any]:
        """
        Predict shortlisting probability.
        
        Args:
            match_score: Match score from TF-IDF cosine similarity
            matched_skills: List of matched skills
            missing_skills: List of missing skills
            resume_text: Full resume text
            job_description: Full job description
            
        Returns:
            Dictionary with probability and risk level
        """
        if self.model is None:
            raise MLModelError("Model not loaded")
        
        # Extract features
        features = self.extract_features(
            match_score,
            matched_skills,
            missing_skills,
            resume_text,
            job_description
        )
        
        try:
            # Predict probability
            probability = self.model.predict_proba(features)[0][1]  # Probability of class 1 (shortlisted)
            
            # Determine risk level
            if probability < 0.4:
                risk_level = "Low"
            elif probability < 0.7:
                risk_level = "Medium"
            else:
                risk_level = "High"
            
            logger.info(f"Predicted shortlist probability: {probability:.4f} ({risk_level})")
            
            return {
                "shortlist_probability": round(float(probability), 4),
                "risk_level": risk_level
            }
        
        except Exception as e:
            logger.error(f"Prediction error: {str(e)}")
            raise MLModelError(f"Prediction failed: {str(e)}")


# Singleton instance
_predictor = None


def get_predictor() -> ShortlistPredictor:
    """Get or create the global predictor instance."""
    global _predictor
    if _predictor is None:
        _predictor = ShortlistPredictor()
    return _predictor
