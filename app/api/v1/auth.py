"""Authentication API endpoints.

Provides routes for user authentication including login, registration,
OAuth2 token generation, and Google OAuth integration.
"""

from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import (
    UserRegister,
    UserLogin,
    UserSession,
    UserToken,
    GoogleLogin,
)

from app.interactors.auth.jwt.login import Login
from app.interactors.auth.jwt.register import Register
from app.interactors.auth.jwt.create_token import CreateToken

from app.interactors.auth.google.auth_google import AuthGoogle

from app.dependencies.get_session import get_session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=UserSession)
async def login(user: UserLogin, session: AsyncSession = Depends(get_session)):
    """Authenticate a user with email and password, returning a session with access token"""
    return await Login.call(user, session)


@router.post("/register", response_model=UserSession, status_code=201)
async def register(user: UserRegister, session: AsyncSession = Depends(get_session)):
    """Register a new user account and return a session with access token"""
    return await Register.call(user, session)


@router.post("/token", response_model=UserToken)
async def create_token(
    session: AsyncSession = Depends(get_session),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """OAuth2-compatible token endpoint for authentication"""
    return await CreateToken.call(form_data.username, form_data.password, session)


@router.get("/google/login", response_model=GoogleLogin)
async def login_google():
    """Get Google OAuth login URL to initiate authentication flow"""
    return GoogleLogin()


@router.get("/google", response_model=UserSession)
async def auth_google(code: str, session: AsyncSession = Depends(get_session)):
    """Complete Google OAuth authentication flow and return user session.
    
    Args:
        code: Authorization code received from Google OAuth redirect.
        session: Database session for user operations.
        
    Returns:
        UserSession: User information and access token.
    """
    return await AuthGoogle.call(code, session)
