import pytest
import datetime
from types import SimpleNamespace
from uuid import UUID

from app.utils.create_access_token import create_access_token
from app.utils.decode_access_token import decode_access_token
from app.models.user import RoleEnum
from app.config import settings


def test_create_access_token_customer():
    """Test creating an access token for a customer user."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )
    access_token = create_access_token(mock_user)
    payload = decode_access_token(access_token)

    assert isinstance(access_token, str)
    assert isinstance(payload, dict)
    assert payload.get("sub") == "00000000-0000-0000-0000-000000000001"
    assert payload.get("exp")
    assert payload.get("role") == RoleEnum.CUSTOMER


def test_create_access_token_manager():
    """Test creating an access token for a manager user."""
    mock_user = SimpleNamespace(
        id=UUID("12345678-1234-1234-1234-123456789012"), role=RoleEnum.MANAGER
    )
    access_token = create_access_token(mock_user)
    payload = decode_access_token(access_token)

    assert isinstance(access_token, str)
    assert payload.get("sub") == "12345678-1234-1234-1234-123456789012"
    assert payload.get("role") == RoleEnum.MANAGER


@pytest.mark.parametrize(
    "user_id,role",
    [
        (UUID("00000000-0000-0000-0000-000000000001"), RoleEnum.CUSTOMER),
        (UUID("ffffffff-ffff-ffff-ffff-ffffffffffff"), RoleEnum.MANAGER),
        (UUID("12345678-9abc-def0-1234-56789abcdef0"), RoleEnum.CUSTOMER),
    ],
)
def test_create_access_token_various_users(user_id, role):
    """Test token creation with various user IDs and roles."""
    mock_user = SimpleNamespace(id=user_id, role=role)
    access_token = create_access_token(mock_user)
    payload = decode_access_token(access_token)

    assert payload["sub"] == str(user_id)
    assert payload["role"] == role


def test_create_access_token_default_expiration():
    """Test that token expiration is set correctly with default settings."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )
    before = datetime.datetime.now(datetime.UTC)
    access_token = create_access_token(mock_user)
    after = datetime.datetime.now(datetime.UTC)

    payload = decode_access_token(access_token)
    exp_timestamp = payload["exp"]
    exp_datetime = datetime.datetime.fromtimestamp(exp_timestamp, tz=datetime.UTC)

    # Check that expiration is approximately correct
    # Note: JWT stores timestamps as seconds, so we compare with second precision
    expected_min = before + datetime.timedelta(
        minutes=settings.access_token_expire_minutes
    )
    expected_max = after + datetime.timedelta(
        minutes=settings.access_token_expire_minutes
    )

    # Allow 1 second tolerance for timing differences and second-precision in JWT
    assert (
        expected_min - datetime.timedelta(seconds=1)
        <= exp_datetime
        <= expected_max + datetime.timedelta(seconds=1)
    )


def test_create_access_token_custom_expiration():
    """Test creating a token with custom expiration time."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )
    custom_expire_minutes = 60

    before = datetime.datetime.now(datetime.UTC)
    access_token = create_access_token(mock_user, expire_minutes=custom_expire_minutes)
    after = datetime.datetime.now(datetime.UTC)

    payload = decode_access_token(access_token)
    exp_timestamp = payload["exp"]
    exp_datetime = datetime.datetime.fromtimestamp(exp_timestamp, tz=datetime.UTC)

    expected_min = before + datetime.timedelta(minutes=custom_expire_minutes)
    expected_max = after + datetime.timedelta(minutes=custom_expire_minutes)

    # Allow 1 second tolerance for timing differences and second-precision in JWT
    assert (
        expected_min - datetime.timedelta(seconds=1)
        <= exp_datetime
        <= expected_max + datetime.timedelta(seconds=1)
    )


def test_create_access_token_short_expiration():
    """Test creating a token with very short expiration time."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )
    access_token = create_access_token(mock_user, expire_minutes=1)
    payload = decode_access_token(access_token)

    assert "exp" in payload
    assert "sub" in payload


def test_create_access_token_structure():
    """Test that the token has the expected JWT structure (3 parts separated by dots)."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )
    access_token = create_access_token(mock_user)

    parts = access_token.split(".")
    assert len(parts) == 3  # JWT has header.payload.signature
    assert all(part for part in parts)  # No empty parts


def test_create_access_token_uniqueness():
    """Test that tokens created at different times are different due to exp timestamp."""
    mock_user = SimpleNamespace(
        id=UUID("00000000-0000-0000-0000-000000000001"), role=RoleEnum.CUSTOMER
    )

    token1 = create_access_token(mock_user)
    import time

    time.sleep(1.1)  # Need >1 second delay since JWT timestamps have second precision
    token2 = create_access_token(mock_user)

    # Tokens should be different due to different exp times
    assert token1 != token2
