"""Utility for password encryption and hashing."""

from pwdlib import PasswordHash


def encrypt_password(password: str) -> str:
    """Hash a plain-text password using a secure hashing algorithm.

    Uses the pwdlib library with recommended settings to create a secure
    password hash. The resulting hash can be safely stored in the database.

    Args:
        password: The plain-text password to hash.

    Returns:
        A hashed password string that can be safely stored.

    Example:
        >>> plain_password = "mySecurePassword123"
        >>> hashed = encrypt_password(plain_password)
        >>> # Store hashed password in database

    Note:
        This function uses a one-way hashing algorithm. The original password
        cannot be recovered from the hash. Use password verification functions
        to validate passwords against the hash.
    """
    password_hash = PasswordHash.recommended()
    return password_hash.hash(password)
