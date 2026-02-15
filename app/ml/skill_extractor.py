"""
Skill extraction from resumes and job descriptions using NLP.
"""
import logging
import re
from typing import List, Set
from app.ml.text_processor import get_nlp

logger = logging.getLogger(__name__)

# Curated skill dictionary
# In production, this would be loaded from a database or external file
SKILLS_DATABASE = {
    # Programming Languages
    "python", "java", "javascript", "js", "typescript", "ts", "c++", "c#", "csharp",
    "ruby", "php", "swift", "kotlin", "go", "golang", "rust", "scala", "r",
    "matlab", "perl", "shell", "bash",
    
    # Web Frameworks
    "react", "reactjs", "angular", "vue", "vuejs", "django", "flask", "fastapi",
    "express", "expressjs", "nodejs", "node.js", "spring", "springboot", "rails",
    "laravel", "asp.net", "nextjs", "next.js", "nuxt", "svelte",
    
    # Databases
    "sql", "mysql", "postgresql", "postgres", "mongodb", "redis", "cassandra",
    "oracle", "sqlite", "mariadb", "dynamodb", "elasticsearch", "neo4j",
    
    # Cloud & DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "k8s", "jenkins", "gitlab",
    "github", "ci/cd", "terraform", "ansible", "cloudformation",
    
    # Data Science & ML
    "machine learning", "ml", "deep learning", "dl", "nlp", "computer vision",
    "tensorflow", "pytorch", "scikit-learn", "sklearn", "pandas", "numpy",
    "keras", "opencv", "jupyter", "spark", "hadoop", "airflow",
    
    # Other Technologies
    "git", "linux", "unix", "rest", "api", "graphql", "microservices",
    "agile", "scrum", "jira", "confluence", "nginx", "apache",
    "html", "css", "sass", "webpack", "babel",
    
    # Soft Skills
    "leadership", "communication", "teamwork", "problem solving",
    "analytical", "critical thinking", "project management",
}

# Skill normalization mapping
SKILL_NORMALIZATION = {
    "js": "javascript",
    "ts": "typescript",
    "py": "python",
    "golang": "go",
    "k8s": "kubernetes",
    "reactjs": "react",
    "vuejs": "vue",
    "nodejs": "node.js",
    "node": "node.js",
    "postgres": "postgresql",
    "sklearn": "scikit-learn",
    "tf": "tensorflow",
    "cv": "computer vision",
}


def normalize_skill(skill: str) -> str:
    """
    Normalize skill name.
    
    Args:
        skill: Raw skill name
        
    Returns:
        Normalized skill name
    """
    skill_lower = skill.lower().strip()
    return SKILL_NORMALIZATION.get(skill_lower, skill_lower)


def extract_skills(text: str) -> List[str]:
    """
    Extract skills from text using pattern matching and NLP.
    
    Args:
        text: Resume or job description text
        
    Returns:
        List of extracted skills
    """
    skills_found: Set[str] = set()
    text_lower = text.lower()
    
    # Method 1: Direct matching against skills database
    for skill in SKILLS_DATABASE:
        # Use word boundaries to avoid partial matches
        pattern = r'\b' + re.escape(skill) + r'\b'
        if re.search(pattern, text_lower):
            normalized = normalize_skill(skill)
            skills_found.add(normalized)
    
    # Method 2: Use spaCy for entity recognition and noun phrases
    nlp = get_nlp()
    doc = nlp(text[:100000])  # Limit text length for performance
    
    # Extract noun chunks that might be skills
    for chunk in doc.noun_chunks:
        chunk_text = chunk.text.lower().strip()
        # Check if it's in our skills database
        if chunk_text in SKILLS_DATABASE:
            normalized = normalize_skill(chunk_text)
            skills_found.add(normalized)
    
    # Method 3: Extract common tech patterns (e.g., "Python 3.9", "AWS Lambda")
    tech_patterns = [
        r'\b([A-Z][a-z]+(?:\.[a-z]+)?)\b',  # CamelCase or dotted names
        r'\b([a-z]+\+\+)\b',  # C++, etc.
        r'\b([A-Z]{2,})\b',  # Acronyms like AWS, GCP
    ]
    
    for pattern in tech_patterns:
        matches = re.findall(pattern, text)
        for match in matches:
            match_lower = match.lower()
            if match_lower in SKILLS_DATABASE:
                normalized = normalize_skill(match_lower)
                skills_found.add(normalized)
    
    # Convert to sorted list for consistent ordering
    skills_list = sorted(list(skills_found))
    
    logger.info(f"Extracted {len(skills_list)} skills from text")
    
    return skills_list


def get_skill_recommendations(missing_skills: List[str]) -> List[str]:
    """
    Generate learning recommendations based on missing skills.
    
    Args:
        missing_skills: List of skills the candidate is missing
        
    Returns:
        List of recommendation strings
    """
    recommendations = []
    
    skill_suggestions = {
        "python": "Learn Python fundamentals through online courses like Python.org tutorials",
        "javascript": "Master JavaScript basics with MDN Web Docs and practice projects",
        "react": "Build React projects following the official React documentation",
        "docker": "Learn Docker containerization for modern application deployment",
        "kubernetes": "Gain Kubernetes orchestration skills through hands-on labs",
        "aws": "Get AWS certified to demonstrate cloud computing expertise",
        "machine learning": "Take ML courses on Coursera or fast.ai",
        "fastapi": "Learn FastAPI for building modern, high-performance APIs",
        "postgresql": "Master PostgreSQL database design and optimization",
        "git": "Learn Git version control fundamentals",
    }
    
    for skill in missing_skills[:5]:  # Limit to top 5 recommendations
        skill_lower = skill.lower()
        if skill_lower in skill_suggestions:
            recommendations.append(skill_suggestions[skill_lower])
        else:
            recommendations.append(f"Develop {skill} skills through online courses and hands-on projects")
    
    return recommendations
