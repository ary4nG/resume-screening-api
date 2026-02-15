"""
Text preprocessing utilities for NLP tasks.
"""
import re
import logging
from typing import List
import spacy
from app.config import settings

logger = logging.getLogger(__name__)

# Load spaCy model lazily
_nlp = None


def get_nlp():
    """Get or load the spaCy NLP model."""
    global _nlp
    if _nlp is None:
        logger.info(f"Loading spaCy model: {settings.SPACY_MODEL}")
        _nlp = spacy.load(settings.SPACY_MODEL)
    return _nlp


def clean_text(text: str) -> str:
    """
    Clean text for NLP processing.
    
    Args:
        text: Raw text
        
    Returns:
        Cleaned text
    """
    # Convert to lowercase
    text = text.lower()
    
    # Remove extra whitespace
    text = " ".join(text.split())
    
    # Remove special characters but keep alphanumeric and spaces
    text = re.sub(r'[^a-zA-Z0-9\s\+\#\.]', ' ', text)
    
    # Remove extra spaces again
    text = " ".join(text.split())
    
    return text


def tokenize(text: str) -> List[str]:
    """
    Tokenize text using spaCy.
    
    Args:
        text: Text to tokenize
        
    Returns:
        List of tokens
    """
    nlp = get_nlp()
    doc = nlp(text)
    
    # Extract tokens (excluding stopwords and punctuation)
    tokens = [
        token.lemma_ for token in doc
        if not token.is_stop and not token.is_punct and token.text.strip()
    ]
    
    return tokens


def preprocess_for_tfidf(text: str) -> str:
    """
    Preprocess text for TF-IDF vectorization.
    
    Args:
        text: Raw text
        
    Returns:
        Preprocessed text ready for TF-IDF
    """
    # Clean text
    text = clean_text(text)
    
    # Tokenize and lemmatize
    tokens = tokenize(text)
    
    # Join tokens back into string
    return " ".join(tokens)
