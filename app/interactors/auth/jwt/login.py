from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from pwdlib import PasswordHash

from app.models.user import User, UserSession, UserLogin

from app.utils.create_access_token import create_access_token
from app.decorators.handle_http_exception import handle_http_exception
from app.logger import get_logger

logger = get_logger(__name__)


class Login:
    """Interactor for user login with JWT authentication.
    
    This interactor handles user authentication by verifying credentials and
    generating access tokens for authenticated users.
    """
    
    @classmethod
    @handle_http_exception
    async def call(cls, user: UserLogin, session: AsyncSession) -> UserSession:
        """Authenticate a user and generate an access token.
        
        Args:
            user (UserLogin): The login credentials (email and password).
            session (AsyncSession): The database session for performing operations.
            
        Returns:
            UserSession: Object containing the authenticated user and access token.
            
        Raises:
            HTTPException: If credentials are incorrect (401).
        """
        email = user.email
        logger.info("Login attempt for email=%s", email)
        user = await cls._authenticate_user(user, session)

        if not user:
            logger.warning("Login failed: invalid credentials for email=%s", email)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect username or password",
                headers={"WWW-Authenticate": "Bearer"},
            )

        logger.info("User id=%s logged in successfully", user.id)
        access_token = create_access_token(user)

        return UserSession(user=user, access_token=access_token)

    @classmethod
    async def _authenticate_user(cls, user: UserLogin, session: AsyncSession) -> User:
        """Verify user credentials against the database.
        
        Args:
            user (UserLogin): The login credentials to verify.
            session (AsyncSession): The database session for querying.
            
        Returns:
            User: The authenticated user if credentials are valid, False otherwise.
        """
        statement = select(User).where(User.email == user.email)
        results = await session.exec(statement)

        current_user = results.one_or_none()

        if not current_user:
            return False

        password_hash = PasswordHash.recommended()

        if not password_hash.verify(user.password, current_user.hashed_password):
            return False

        return current_user
