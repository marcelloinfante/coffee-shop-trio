"""Admin panel authentication backend.

Provides authentication for the SQLAdmin admin interface using JWT tokens
and manager role verification.
"""

from uuid import UUID

from jose import JWTError

from starlette.requests import Request
from sqladmin.authentication import AuthenticationBackend

from app.models.user import User, UserLogin, RoleEnum
from app.interactors.auth.jwt.login import Login

from app.dependencies.get_session import get_session
from app.utils.decode_access_token import decode_access_token


class AdminAuth(AuthenticationBackend):
    """Authentication backend for SQLAdmin admin panel.
    
    Handles login, logout, and authentication verification for the admin interface.
    Only allows users with MANAGER role to access the admin panel.
    """
    
    async def login(self, request: Request) -> bool:
        """Authenticate admin user and create session.
        
        Args:
            request: The HTTP request containing login credentials.
            
        Returns:
            bool: True if authentication successful and user is a manager.
        """
        form = await request.form()

        session_generator = get_session()
        session = await anext(session_generator)

        user = UserLogin(email=form["username"], password=form["password"])
        response = await Login.call(user, session)

        if response.user.role is not RoleEnum.MANAGER:
            return False

        request.session.update({"access_token": response.access_token})

        return True

    async def logout(self, request: Request) -> bool:
        """Clear the admin session.
        
        Args:
            request: The HTTP request.
            
        Returns:
            bool: Always True after clearing session.
        """
        request.session.clear()
        return True

    async def authenticate(self, request: Request) -> bool:
        """Verify admin authentication on each request.
        
        Args:
            request: The HTTP request containing session data.
            
        Returns:
            bool: True if user is authenticated and has MANAGER role.
        """
        token = request.session.get("access_token")

        if not token:
            return False

        try:
            payload = decode_access_token(token)
            user_id = payload.get("sub")

        except JWTError:
            return False

        session_generator = get_session()
        session = await anext(session_generator)

        user = await session.get(User, UUID(user_id))

        if user is None:
            return False

        if user.role is not RoleEnum.MANAGER:
            return False

        return True
