"""
Authentication service for user management and authentication.
"""
import logging
from datetime import timedelta
from sqlalchemy.orm import Session
from app.models.user import User, UserRole
from app.schemas.auth import UserCreate, Token
from app.utils.security import hash_password, verify_password, create_access_token
from app.utils.exceptions import AuthenticationError, AuthorizationError
from app.config import settings

logger = logging.getLogger(__name__)


class AuthService:
    """Service for authentication operations."""
    
    @staticmethod
    def create_user(db: Session, user_data: UserCreate) -> User:
        """
        Create a new user.
        
        Args:
            db: Database session
            user_data: User creation data
            
        Returns:
            Created user
            
        Raises:
            AuthenticationError: If email already exists
        """
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == user_data.email).first()
        if existing_user:
            raise AuthenticationError(f"User with email {user_data.email} already exists")
        
        # Hash password
        hashed_password = hash_password(user_data.password)
        
        # Create user
        user = User(
            email=user_data.email,
            hashed_password=hashed_password,
            role=user_data.role
        )
        
        db.add(user)
        db.commit()
        db.refresh(user)
        
        logger.info(f"Created user: {user.email} with role {user.role}")
        
        return user
    
    @staticmethod
    def authenticate_user(db: Session, email: str, password: str) -> User:
        """
        Authenticate a user.
        
        Args:
            db: Database session
            email: User email
            password: User password
            
        Returns:
            Authenticated user
            
        Raises:
            AuthenticationError: If credentials are invalid
        """
        user = db.query(User).filter(User.email == email).first()
        
        if not user:
            raise AuthenticationError("Invalid email or password")
        
        if not verify_password(password, user.hashed_password):
            raise AuthenticationError("Invalid email or password")
        
        logger.info(f"User authenticated: {user.email}")
        
        return user
    
    @staticmethod
    def create_token(user: User) -> Token:
        """
        Create JWT token for user.
        
        Args:
            user: User to create token for
            
        Returns:
            JWT token
        """
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.email, "role": user.role.value},
            expires_delta=access_token_expires
        )
        
        return Token(access_token=access_token)
    
    @staticmethod
    def get_user_by_email(db: Session, email: str) -> User:
        """
        Get user by email.
        
        Args:
            db: Database session
            email: User email
            
        Returns:
            User or None
        """
        return db.query(User).filter(User.email == email).first()
    
    @staticmethod
    def verify_role(user: User, required_role: UserRole):
        """
        Verify user has required role.
        
        Args:
            user: User to check
            required_role: Required role
            
        Raises:
            AuthorizationError: If user doesn't have required role
        """
        if user.role != required_role and user.role != UserRole.ADMIN:
            raise AuthorizationError(f"User requires {required_role} role")
