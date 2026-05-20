from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from pydantic import EmailStr

from pwdlib import PasswordHash

from app.models.user import User, UserToken

from app.utils.create_access_token import create_access_token
from app.decorators.handle_http_exception import handle_http_exception


class CreateToken:
    @classmethod
    @handle_http_exception
    async def call(
        cls, username: EmailStr, password: str, session: AsyncSession
    ) -> UserToken:
        user = await cls._authenticate_user(username, password, session)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = create_access_token(user.id)

        return UserToken(access_token=access_token)

    @classmethod
    async def _authenticate_user(
        cls, username: EmailStr, password: str, session: AsyncSession
    ) -> User:
        statement = select(User).where(User.email == username)
        results = await session.exec(statement)

        user = results.one_or_none()

        if not user or not password:
            return False

        password_hash = PasswordHash.recommended()

        if not password_hash.verify(password, user.hashed_password):
            return False

        return user
