import pytest
import time
import datetime
from types import SimpleNamespace
from uuid import UUID
from jose import jwt, JWTError

from app.utils.decode_access_token import decode_access_token
from app.utils.create_access_token import create_access_token
from app.models.user import RoleEnum
from app.config import settings


JWT_SECRET = settings.secret_key.get_secret_value()


def test_decode_access_token_customer():
    """Test decoding a valid customer token."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )
    access_token = create_access_token(mock_user)
    payload = decode_access_token(access_token)

    assert isinstance(payload, dict)
    assert payload["sub"] == "00000000-0000-0000-0000-000000000001"
    assert payload["exp"]
    assert payload["role"] == RoleEnum.CUSTOMER


def test_decode_access_token_manager():
    """Test decoding a valid manager token."""
    mock_user = SimpleNamespace(
        id=UUID("12345678-1234-1234-1234-123456789012"), role=RoleEnum.MANAGER
    )
    access_token = create_access_token(mock_user)
    payload = decode_access_token(access_token)

    assert payload["sub"] == "12345678-1234-1234-1234-123456789012"
    assert payload["role"] == RoleEnum.MANAGER


def test_decode_access_token_invalid_string():
    """Test that an invalid token string raises JWTError."""
    with pytest.raises(JWTError):
        decode_access_token("invalid token")


def test_decode_access_token_with_integer():
    """Test that passing an integer raises an exception."""
    with pytest.raises(Exception):
        decode_access_token(0)


def test_decode_access_token_with_none():
    """Test that passing None raises an exception."""
    with pytest.raises(Exception):
        decode_access_token(None)


def test_decode_access_token_empty_string():
    """Test that an empty string raises JWTError."""
    with pytest.raises(JWTError):
        decode_access_token("")


def test_decode_access_token_malformed_jwt():
    """Test various malformed JWT formats."""
    malformed_tokens = [
        "header.payload",  # Missing signature
        "header",  # Only one part
        "a.b.c.d",  # Too many parts
        "...",  # Empty parts
    ]

    for token in malformed_tokens:
        with pytest.raises(JWTError):
            decode_access_token(token)


def test_decode_access_token_wrong_signature():
    """Test that a token signed with wrong key fails validation."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )

    # Create token with different secret
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)
    to_encode = {"sub": str(mock_user.id), "exp": expire, "role": mock_user.role}
    wrong_token = jwt.encode(to_encode, "wrong_secret_key", algorithm="HS256")

    with pytest.raises(JWTError):
        decode_access_token(wrong_token)


def test_decode_access_token_wrong_algorithm():
    """Test that a token signed with wrong algorithm fails validation."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )

    # Create token with different algorithm
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)
    to_encode = {"sub": str(mock_user.id), "exp": expire, "role": mock_user.role}
    wrong_algo_token = jwt.encode(to_encode, JWT_SECRET, algorithm="HS512")

    with pytest.raises(JWTError):
        decode_access_token(wrong_algo_token)


def test_decode_expired_token():
    """Test that an expired token raises JWTError."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )

    # Create token that expires immediately
    expire = datetime.datetime.now(datetime.UTC) - datetime.timedelta(seconds=1)
    to_encode = {"sub": str(mock_user.id), "exp": expire, "role": mock_user.role}
    expired_token = jwt.encode(
        to_encode, JWT_SECRET, algorithm=settings.hash_algorithm
    )

    # Wait a moment to ensure it's expired
    time.sleep(0.1)

    with pytest.raises(JWTError):
        decode_access_token(expired_token)


def test_decode_token_missing_fields():
    """Test decoding a token with missing required fields."""
    # Token without 'sub' field
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)
    to_encode = {"exp": expire, "role": RoleEnum.CUSTOMER}  # Missing 'sub'
    token_without_sub = jwt.encode(
        to_encode, JWT_SECRET, algorithm=settings.hash_algorithm
    )

    # Should decode but won't have 'sub'
    payload = decode_access_token(token_without_sub)
    assert "sub" not in payload
    assert payload["role"] == RoleEnum.CUSTOMER


@pytest.mark.parametrize(
    "invalid_input",
    [
        123,
        12.34,
        [],
        {},
        True,
        False,
    ],
)
def test_decode_access_token_invalid_types(invalid_input):
    """Test that various invalid input types raise exceptions."""
    with pytest.raises(Exception):
        decode_access_token(invalid_input)
