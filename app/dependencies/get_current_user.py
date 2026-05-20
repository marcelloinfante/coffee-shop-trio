from uuid import UUID
from typing import Literal

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from sqlmodel.ext.asyncio.session import AsyncSession

from jose import JWTError

from app.models.user import User, RoleEnum

from app.dependencies.get_session import get_session
from app.utils.decode_access_token import decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")


class GetCurrentUser:
    def __init__(self, role: RoleEnum = RoleEnum.CUSTOMER):
        self.role = role

    async def __call__(
        self,
        session: AsyncSession = Depends(get_session),
        token: str = Depends(oauth2_scheme),
    ) -> User:
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

        try:
            payload = decode_access_token(token)
            user_id: str = payload.get("sub")

        except JWTError:
            raise credentials_exception

        user = await session.get(User, UUID(user_id))

        if user is None:
            raise credentials_exception

        if self.role is RoleEnum.MANAGER:
            token_role = payload.get("role")

            if token_role != "manager" or user.role is not RoleEnum.MANAGER:
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Manager access required",
                )

        return user
