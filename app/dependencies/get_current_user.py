"""User authentication dependency for FastAPI routes.

Provides JWT-based user authentication and role-based access control.
"""

from uuid import UUID
from typing import Literal

from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from sqlmodel.ext.asyncio.session import AsyncSession

from jose import JWTError

from app.models.user import User, RoleEnum

from app.dependencies.get_session import get_session
from app.utils.decode_access_token import decode_access_token
from app.logger import get_logger

logger = get_logger(__name__)

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="auth/token")


class GetCurrentUser:
    """Dependency for authenticating and authorizing users from JWT tokens.

    This dependency validates JWT tokens, retrieves the authenticated user,
    and optionally enforces role-based access control.

    Attributes:
        role: The minimum role required to access the endpoint.
              Defaults to CUSTOMER (any authenticated user).
              Set to MANAGER to restrict access to managers only.
    """

    def __init__(self, role: RoleEnum = RoleEnum.CUSTOMER):
        """Initialize the dependency with a required role.

        Args:
            role: The role required to access the endpoint.
                  Defaults to CUSTOMER (any authenticated user).
        """
        self.role = role

    async def __call__(
        self,
        session: AsyncSession = Depends(get_session),
        token: str = Depends(oauth2_scheme),
    ) -> User:
        """Authenticate user from JWT token and enforce role requirements.

        Args:
            session: Database session for querying user data.
            token: JWT access token from the Authorization header.

        Returns:
            User: The authenticated user object.

        Raises:
            HTTPException: 401 if token is invalid or user not found.
            HTTPException: 403 if user doesn't have required role (MANAGER).
        """
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

        try:
            payload = decode_access_token(token)
            user_id: str = payload.get("sub")

            if user_id is None:
                raise credentials_exception

            user = await session.get(User, UUID(user_id))

        except (JWTError, ValueError, TypeError):
            logger.warning("JWT validation failed: invalid or malformed token")
            raise credentials_exception

        if user is None:
            logger.warning("JWT references unknown user id=%s", user_id)
            raise credentials_exception

        if self.role is RoleEnum.MANAGER:
            token_role = payload.get("role")

            if token_role != "manager" or user.role is not RoleEnum.MANAGER:
                logger.warning(
                    "Forbidden: user id=%s lacks manager role", user.id
                )
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail="Manager access required",
                )

        return user
