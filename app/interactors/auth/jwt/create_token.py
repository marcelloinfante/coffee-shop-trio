from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from pydantic import EmailStr

from pwdlib import PasswordHash

from app.models.user import User, UserToken

from app.utils.create_access_token import create_access_token
from app.decorators.handle_http_exception import handle_http_exception
from app.logger import get_logger

logger = get_logger(__name__)


class CreateToken:
    """Interactor for creating access tokens via OAuth2 password flow.
    
    This interactor implements the OAuth2 password bearer token authentication
    by verifying credentials and generating JWT access tokens.
    """
    
    @classmethod
    @handle_http_exception
    async def call(
        cls, username: EmailStr, password: str, session: AsyncSession
    ) -> UserToken:
        """Create an access token for authenticated user.
        
        Args:
            username (EmailStr): The user's email address.
            password (str): The user's password.
            session (AsyncSession): The database session for performing operations.
            
        Returns:
            UserToken: Object containing the generated access token.
            
        Raises:
            HTTPException: If credentials are incorrect (401).
        """
        logger.info("Token request for username=%s", username)
        user = await cls._authenticate_user(username, password, session)

        if not user:
            logger.warning("Token request failed: invalid credentials for username=%s", username)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        logger.info("Token issued for user id=%s", user.id)
        access_token = create_access_token(user)

        return UserToken(access_token=access_token)

    @classmethod
    async def _authenticate_user(
        cls, username: EmailStr, password: str, session: AsyncSession
    ) -> User:
        """Verify user credentials against the database.
        
        Args:
            username (EmailStr): The user's email address.
            password (str): The user's password.
            session (AsyncSession): The database session for querying.
            
        Returns:
            User: The authenticated user if credentials are valid, False otherwise.
        """
        statement = select(User).where(User.email == username)
        results = await session.exec(statement)

        user = results.one_or_none()

        if not user or not password:
            return False

        password_hash = PasswordHash.recommended()

        if not password_hash.verify(password, user.hashed_password):
            return False

        return user
