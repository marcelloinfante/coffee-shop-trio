import pytest

import datetime
from jose import jwt
from types import SimpleNamespace
from uuid import UUID

from fastapi.exceptions import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.dependencies.get_current_user import GetCurrentUser
from app.utils.create_access_token import create_access_token

from app.models.user import User, RoleEnum

from tests.factories.user import UserFactory

from app.config import settings


@pytest.mark.asyncio
async def test_get_current_user(session: AsyncSession):
    """Test successful authentication with a valid token."""
    created_user = await UserFactory().create(session)

    token = create_access_token(created_user)

    user = await GetCurrentUser()(session, token)

    assert User.model_validate(user)
    assert user.id == created_user.id
    assert user.email == created_user.email


@pytest.mark.asyncio
async def test_get_current_user_with_default_role(session: AsyncSession):
    """Test that GetCurrentUser defaults to CUSTOMER role requirement."""
    created_user = await UserFactory(role=RoleEnum.CUSTOMER).create(session)

    token = create_access_token(created_user)

    # Should succeed with default role (CUSTOMER)
    user = await GetCurrentUser()(session, token)

    assert user.id == created_user.id


@pytest.mark.asyncio
async def test_get_current_user_with_expired_token(session: AsyncSession):
    """Test that expired tokens are rejected."""
    created_user = await UserFactory().create(session)

    expire = datetime.datetime.now(datetime.UTC) - datetime.timedelta(minutes=10)

    to_encode = {"sub": str(created_user.id), "exp": expire}

    token = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.hash_algorithm
    )

    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser()(session, token)

    assert exc_info.value.status_code == 401
    assert "Could not validate credentials" in exc_info.value.detail


@pytest.mark.asyncio
async def test_get_current_user_with_invalid_token(session: AsyncSession):
    """Test that malformed/invalid tokens are rejected."""
    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser()(session, "invalid_token")

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_with_deleted_user(session: AsyncSession):
    """Test that tokens for deleted users are rejected."""
    created_user = await UserFactory().create(session)

    token = create_access_token(created_user)

    await session.delete(created_user)
    await session.commit()

    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser()(session, token)

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_with_nonexistent_user_id(session: AsyncSession):
    """Test that tokens with non-existent user IDs are rejected."""
    mock_user = SimpleNamespace(
        id=UUID("4620d19b-f086-4fdd-a4c3-f1daa2a99317"), role=RoleEnum.CUSTOMER
    )
    token = create_access_token(mock_user)

    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser()(session, token)

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_with_missing_sub_claim(session: AsyncSession):
    """Test that tokens without 'sub' claim are rejected."""
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)

    # Create token without 'sub' claim
    to_encode = {"exp": expire, "role": "customer"}

    token = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.hash_algorithm
    )

    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser()(session, token)

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_with_invalid_uuid_in_sub(session: AsyncSession):
    """Test that tokens with invalid UUID format in 'sub' are rejected."""
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)

    # Create token with invalid UUID
    to_encode = {"sub": "not-a-valid-uuid", "exp": expire}

    token = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.hash_algorithm
    )

    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser()(session, token)

    assert exc_info.value.status_code == 401


@pytest.mark.asyncio
async def test_get_current_user_manager_role_with_manager_user(session: AsyncSession):
    """Test that manager users can access manager-restricted endpoints."""
    manager_user = await UserFactory(role=RoleEnum.MANAGER).create(session)

    token = create_access_token(manager_user)

    # Should succeed with MANAGER role requirement
    user = await GetCurrentUser(role=RoleEnum.MANAGER)(session, token)

    assert user.id == manager_user.id
    assert user.role == RoleEnum.MANAGER


@pytest.mark.asyncio
async def test_get_current_user_manager_role_with_customer_user(session: AsyncSession):
    """Test that customer users are rejected from manager-restricted endpoints."""
    customer_user = await UserFactory(role=RoleEnum.CUSTOMER).create(session)

    token = create_access_token(customer_user)

    # Should fail with 403 when customer tries to access manager endpoint
    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser(role=RoleEnum.MANAGER)(session, token)

    assert exc_info.value.status_code == 403
    assert "Manager access required" in exc_info.value.detail


@pytest.mark.asyncio
async def test_get_current_user_manager_role_mismatch_in_token(session: AsyncSession):
    """Test rejection when token claims manager role but DB has customer role."""
    customer_user = await UserFactory(role=RoleEnum.CUSTOMER).create(session)

    # Manually create a token that claims manager role
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)
    to_encode = {
        "sub": str(customer_user.id),
        "role": "manager",  # Token says manager
        "exp": expire,
    }

    token = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.hash_algorithm
    )

    # Should fail because DB role is CUSTOMER, not MANAGER
    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser(role=RoleEnum.MANAGER)(session, token)

    assert exc_info.value.status_code == 403


@pytest.mark.asyncio
async def test_get_current_user_manager_role_mismatch_in_db(session: AsyncSession):
    """Test rejection when token claims customer but DB has manager role (edge case)."""
    manager_user = await UserFactory(role=RoleEnum.MANAGER).create(session)

    # Manually create a token that claims customer role
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(minutes=30)
    to_encode = {
        "sub": str(manager_user.id),
        "role": "customer",  # Token says customer
        "exp": expire,
    }

    token = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.hash_algorithm
    )

    # Should fail because token role is customer, not manager
    with pytest.raises(HTTPException) as exc_info:
        await GetCurrentUser(role=RoleEnum.MANAGER)(session, token)

    assert exc_info.value.status_code == 403


@pytest.mark.asyncio
async def test_get_current_user_customer_role_allows_both_roles(session: AsyncSession):
    """Test that CUSTOMER role requirement allows both customers and managers."""
    customer_user = await UserFactory(role=RoleEnum.CUSTOMER).create(session)
    manager_user = await UserFactory(role=RoleEnum.MANAGER).create(session)

    customer_token = create_access_token(customer_user)
    manager_token = create_access_token(manager_user)

    # Both should succeed with CUSTOMER role requirement (default)
    customer_result = await GetCurrentUser()(session, customer_token)
    manager_result = await GetCurrentUser()(session, manager_token)

    assert customer_result.id == customer_user.id
    assert manager_result.id == manager_user.id
