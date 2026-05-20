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
    return await Login.call(user, session)


@router.post("/register", response_model=UserSession, status_code=201)
async def register(user: UserRegister, session: AsyncSession = Depends(get_session)):
    return await Register.call(user, session)


@router.post("/token", response_model=UserToken)
async def create_token(
    session: AsyncSession = Depends(get_session),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    return await CreateToken.call(form_data.username, form_data.password, session)


@router.get("/google/login", response_model=GoogleLogin)
async def login_google():
    return GoogleLogin()


@router.get("/google", response_model=UserSession)
async def auth_google(code: str, session: AsyncSession = Depends(get_session)):
    return await AuthGoogle.call(code, session)
