from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from pwdlib import PasswordHash

from app.models.user import User, UserSession, UserLogin

from app.utils.create_access_token import create_access_token
from app.decorators.handle_http_exception import handle_http_exception


class Login:
    @classmethod
    @handle_http_exception
    async def call(cls, user: UserLogin, session: AsyncSession) -> UserSession:
        user = await cls._authenticate_user(user, session)

        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        access_token = create_access_token(user.id)

        return UserSession(user=user, access_token=access_token)

    @classmethod
    async def _authenticate_user(cls, user: UserLogin, session: AsyncSession) -> User:
        statement = select(User).where(User.email == user.email)
        results = await session.exec(statement)

        current_user = results.one_or_none()

        if not current_user:
            return False

        password_hash = PasswordHash.recommended()

        if not password_hash.verify(user.password, current_user.hashed_password):
            return False

        return current_user
