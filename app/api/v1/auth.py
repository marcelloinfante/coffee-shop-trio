"""Authentication API endpoints.

Provides routes for user authentication including login, registration,
OAuth2 token generation, and Google OAuth integration.
"""

from typing import Annotated

from fastapi import APIRouter, Body, Depends, Query
from fastapi.security import OAuth2PasswordRequestForm

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import (
    UserRegister,
    UserLogin,
    UserSession,
    UserToken,
    GoogleLogin,
    UserTokenRequest,
)
from app.models.base import ErrorResponse, ValidationErrorResponse

from app.interactors.auth.jwt.login import Login
from app.interactors.auth.jwt.register import Register
from app.interactors.auth.jwt.create_token import CreateToken

from app.interactors.auth.google.auth_google import AuthGoogle

from app.dependencies.get_session import get_session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/login",
    response_model=UserSession,
    summary="Login with email and password",
    description="Authenticate a user with email/password credentials and return a JWT-backed session payload.",
    response_description="Authenticated user session",
    responses={
        200: UserSession.openapi_response("Authenticated user session"),
        401: ErrorResponse.openapi_response_with_detail(
            "Authentication failed",
            "Incorrect username or password",
        ),
        422: ValidationErrorResponse.openapi_response("Invalid login payload"),
    },
)
async def login(
    user: Annotated[
        UserLogin,
        Body(
            openapi_examples=UserLogin.openapi_examples(
                summary="Email/password login request"
            )
        ),
    ],
    session: AsyncSession = Depends(get_session),
):
    """Authenticate a user with email and password, returning a session with access token"""
    return await Login.call(user, session)


@router.post(
    "/register",
    response_model=UserSession,
    status_code=201,
    summary="Register a new user",
    description="Create a new user account and immediately return an authenticated session.",
    response_description="Created user session",
    responses={
        201: UserSession.openapi_response("Created user session"),
        422: ValidationErrorResponse.openapi_response("Invalid registration payload"),
    },
)
async def register(
    user: Annotated[
        UserRegister,
        Body(
            openapi_examples=UserRegister.openapi_examples(
                summary="New user registration request"
            )
        ),
    ],
    session: AsyncSession = Depends(get_session),
):
    """Register a new user account and return a session with access token"""
    return await Register.call(user, session)


@router.post(
    "/token",
    response_model=UserToken,
    summary="Create an OAuth2 bearer token",
    description="Authenticate with the OAuth2 password flow form fields and return a bearer token for API access.",
    response_description="OAuth2 bearer token",
    responses={
        200: UserToken.openapi_response("OAuth2 bearer token"),
        401: ErrorResponse.openapi_response_with_detail(
            "Authentication failed",
            "Incorrect username or password",
        ),
        422: ValidationErrorResponse.openapi_response("Invalid OAuth2 form payload"),
    },
    openapi_extra={"requestBody": UserTokenRequest.openapi_request_body()},
)
async def create_token(
    session: AsyncSession = Depends(get_session),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    """OAuth2-compatible token endpoint for authentication"""
    return await CreateToken.call(form_data.username, form_data.password, session)


@router.get(
    "/google/login",
    response_model=GoogleLogin,
    summary="Get the Google OAuth login URL",
    description="Return the Google authorization URL that starts the OAuth login flow.",
    response_description="Google OAuth login URL",
    responses={200: GoogleLogin.openapi_response("Google OAuth login URL")},
)
async def login_google():
    """Get Google OAuth login URL to initiate authentication flow"""
    return GoogleLogin()


@router.get(
    "/google",
    response_model=UserSession,
    summary="Complete the Google OAuth flow",
    description="Exchange the Google authorization code for a user session in this API.",
    response_description="Authenticated user session",
    responses={
        200: UserSession.openapi_response("Authenticated user session"),
        422: ValidationErrorResponse.openapi_response(
            "Missing or invalid Google authorization code"
        ),
    },
)
async def auth_google(
    code: Annotated[
        str,
        Query(
            description="Authorization code returned by Google after the user grants consent."
        ),
    ],
    session: AsyncSession = Depends(get_session),
):
    """Complete Google OAuth authentication flow and return user session.

    Args:
        code: Authorization code received from Google OAuth redirect.
        session: Database session for user operations.

    Returns:
        UserSession: User information and access token.
    """
    return await AuthGoogle.call(code, session)
