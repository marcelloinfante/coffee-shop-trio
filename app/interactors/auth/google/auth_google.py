import httpx

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserSession, GoogleAuth, GoogleAuth, AuthTypeEnum

from app.config import settings

from app.utils.create_access_token import create_access_token
from app.decorators.handle_http_exception import handle_http_exception


class AuthGoogle:
    """Interactor for handling Google OAuth authentication.
    
    This interactor processes Google OAuth authorization codes, exchanges them
    for access tokens, retrieves user information from Google, and creates or
    updates user accounts in the system.
    """
    
    @classmethod
    @handle_http_exception
    async def call(cls, code: str, session: AsyncSession) -> UserSession:
        """Authenticate a user via Google OAuth.
        
        Args:
            code (str): The authorization code received from Google OAuth flow.
            session (AsyncSession): The database session for performing operations.
            
        Returns:
            UserSession: Object containing the user information and access token.
            
        Raises:
            Exception: If unable to fetch access token or user info from Google.
        """
        token_url = "https://accounts.google.com/o/oauth2/token"
        data = {
            "code": code,
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "redirect_uri": settings.google_redirect_url,
            "grant_type": "authorization_code",
        }
        async with httpx.AsyncClient() as client:
            response = await client.post(token_url, data=data)

            if response.status_code != 200:
                raise Exception("Failed to fetch access token from Google")

            access_token = response.json().get("access_token")
            user_info = await client.get(
                "https://www.googleapis.com/oauth2/v1/userinfo",
                headers={"Authorization": f"Bearer {access_token}"},
            )

            if user_info.status_code != 200:
                raise Exception("Failed to fetch user info from Google")

            user_google = GoogleAuth.model_validate(user_info.json())

        statement = select(User).where(User.email == user_google.email)

        results = await session.exec(statement)
        user = results.one_or_none()

        if not user:
            user = User(
                email=user_google.email,
                first_name=user_google.given_name,
                last_name=user_google.family_name,
                auth_type=AuthTypeEnum.GOOGLE,
            )

            session.add(user)
            await session.commit()
            await session.refresh(user)

        access_token = create_access_token(user)

        return UserSession(user=user, access_token=access_token)
