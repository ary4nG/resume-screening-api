"""
Authentication routes for registration and login.
"""
import logging
from fastapi import APIRouter, Depends, HTTPException, status, Form
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.auth import UserCreate, UserResponse, Token, LoginRequest
from app.services.auth_service import AuthService
from app.utils.exceptions import AuthenticationError

logger = logging.getLogger(__name__)

router = APIRouter(tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Register a new user.
    
    - **email**: User email address
    - **password**: Password (min 8 characters)
    - **role**: User role (student, recruiter, admin)
    """
    try:
        user = AuthService.create_user(db, user_data)
        return user
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/login", response_model=Token)
async def login(
    login_data: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Login and get JWT access token.
    
    - **email**: User email
    - **password**: User password
    """
    try:
        user = AuthService.authenticate_user(db, login_data.email, login_data.password)
        token = AuthService.create_token(user)
        return token
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e),
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.post("/token", response_model=Token)
async def token(
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db)
):
    """
    OAuth2 compatible token endpoint for Swagger UI.
    
    **For Swagger UI Authorize button:**
    - Use your **email** as the username
    - Use your **password** as the password
    - Leave client_id and client_secret empty
    """
    try:
        # username is actually the email for our system
        user = AuthService.authenticate_user(db, username, password)
        token = AuthService.create_token(user)
        return token
    except AuthenticationError as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
