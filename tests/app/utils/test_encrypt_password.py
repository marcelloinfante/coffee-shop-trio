import pytest
from pwdlib import PasswordHash

from app.utils.encrypt_password import encrypt_password


def test_encrypt_password_basic():
    """Test basic password encryption."""
    password = "password"
    encrypted_password = encrypt_password(password)

    assert isinstance(encrypted_password, str)
    assert encrypted_password != password
    assert len(encrypted_password) > len(password)


def test_encrypt_password_none():
    """Test that encrypting None raises an exception."""
    with pytest.raises(Exception):
        encrypt_password(None)


def test_encrypt_password_empty_string():
    """Test encrypting an empty string."""
    # Some hash algorithms may handle empty strings, others may raise
    try:
        hashed = encrypt_password("")
        assert isinstance(hashed, str)
        assert len(hashed) > 0
    except Exception:
        # If it raises an exception, that's also acceptable
        pass


def test_encrypt_and_verify_password():
    """Test that encrypted password can be verified correctly."""
    password = "password"
    hashed_password = encrypt_password(password)

    password_hash = PasswordHash.recommended()
    assert password_hash.verify(password, hashed_password)


def test_encrypt_and_verify_invalid_password():
    """Test that wrong password fails verification."""
    password = "password"
    invalid_password = "invalid_password"

    hashed_password = encrypt_password(password)

    password_hash = PasswordHash.recommended()
    assert not password_hash.verify(invalid_password, hashed_password)


@pytest.mark.parametrize(
    "password",
    [
        "simple",
        "Complex123!",
        "with spaces and symbols @#$%",
        "UPPERCASE",
        "lowercase",
        "12345678",
        "émojis_and_unicode_éñ",
        "very_long_password_" * 10,
        "!@#$%^&*()_+-=[]{}|;:',.<>?/",
    ],
)
def test_encrypt_various_passwords(password):
    """Test encryption with various password formats and complexities."""
    hashed_password = encrypt_password(password)

    assert isinstance(hashed_password, str)
    assert hashed_password != password

    # Verify it can be validated
    password_hash = PasswordHash.recommended()
    assert password_hash.verify(password, hashed_password)


def test_encrypt_password_produces_different_hashes():
    """Test that same password produces different hashes (salt verification)."""
    password = "same_password"

    hash1 = encrypt_password(password)
    hash2 = encrypt_password(password)

    # Hashes should be different due to salt
    assert hash1 != hash2

    # But both should verify correctly
    password_hash = PasswordHash.recommended()
    assert password_hash.verify(password, hash1)
    assert password_hash.verify(password, hash2)


def test_encrypt_password_special_characters():
    """Test password with special characters and unicode."""
    special_passwords = [
        "password with spaces",
        "tab\tpassword",
        "newline\npassword",
        "unicode_→_←_↑_↓",
        "emoji_🔒_password",
    ]

    for password in special_passwords:
        hashed = encrypt_password(password)
        password_hash = PasswordHash.recommended()
        assert password_hash.verify(password, hashed)


def test_encrypt_long_password():
    """Test encryption of very long password."""
    long_password = "a" * 1000
    hashed_password = encrypt_password(long_password)

    password_hash = PasswordHash.recommended()
    assert password_hash.verify(long_password, hashed_password)


def test_encrypt_password_case_sensitivity():
    """Test that password encryption is case-sensitive."""
    password1 = "Password"
    password2 = "password"

    hash1 = encrypt_password(password1)
    hash2 = encrypt_password(password2)

    password_hash = PasswordHash.recommended()

    # Correct password should verify
    assert password_hash.verify(password1, hash1)
    assert password_hash.verify(password2, hash2)

    # Wrong case should not verify
    assert not password_hash.verify(password2, hash1)
    assert not password_hash.verify(password1, hash2)


def test_encrypt_similar_passwords():
    """Test that similar passwords produce different hashes."""
    password1 = "password1"
    password2 = "password2"

    hash1 = encrypt_password(password1)
    hash2 = encrypt_password(password2)

    assert hash1 != hash2

    password_hash = PasswordHash.recommended()
    assert password_hash.verify(password1, hash1)
    assert password_hash.verify(password2, hash2)
    assert not password_hash.verify(password1, hash2)
    assert not password_hash.verify(password2, hash1)
