"""Utility for creating JWT access tokens."""

import datetime
from jose import jwt

from app.config import settings
from app.models.user import User


def create_access_token(
    user: User, expire_minutes: int = settings.access_token_expire_minutes
) -> str:
    """Create a JWT access token for a user.

    Generates a JWT token containing the user's ID, role, and expiration time.
    The token is signed using the application's secret key and hash algorithm.

    Args:
        user: The user object for whom to create the access token.
        expire_minutes: Number of minutes until the token expires.
            Defaults to the configured access token expiration time.

    Returns:
        A signed JWT access token string.

    Example:
        >>> user = User(id=1, role="customer")
        >>> token = create_access_token(user)
        >>> # token can now be used for authentication
    """
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(
        minutes=expire_minutes
    )

    to_encode = {"sub": str(user.id), "exp": expire, "role": user.role}
    access_token = jwt.encode(
        to_encode,
        settings.secret_key.get_secret_value(),
        algorithm=settings.hash_algorithm,
    )

    return access_token
