"""Utility for decoding JWT access tokens."""

from jose import jwt
from app.config import settings


def decode_access_token(access_token: str) -> dict:
    """Decode and verify a JWT access token.

    Validates the token signature and extracts the payload data including
    user ID, role, and expiration time.

    Args:
        access_token: The JWT token string to decode.

    Returns:
        A dictionary containing the decoded token payload with keys:
            - sub: The user ID (as a string)
            - exp: The expiration timestamp
            - role: The user's role

    Raises:
        JWTError: If the token is invalid, expired, or has an invalid signature.

    Example:
        >>> token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
        >>> payload = decode_access_token(token)
        >>> user_id = payload["sub"]
    """
    return jwt.decode(
        access_token,
        settings.secret_key.get_secret_value(),
        algorithms=[settings.hash_algorithm],
    )
