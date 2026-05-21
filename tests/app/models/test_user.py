import pytest
from uuid import UUID
from datetime import datetime
import asyncio

import pytest
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.exc import IntegrityError
from pydantic import ValidationError

from app.models.user import User, RoleEnum

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_create_user(session: AsyncSession):
    user_factory = UserFactory()
    user = await user_factory.create(session)

    assert isinstance(user, User)
    assert isinstance(user.id, UUID)
    assert isinstance(user.role, RoleEnum)
    assert isinstance(user.email, str)
    assert isinstance(user.first_name, str)
    assert isinstance(user.last_name, str)
    assert isinstance(user.hashed_password, str)
    assert isinstance(user.created_at, datetime)
    assert isinstance(user.updated_at, datetime)

    assert user.email == user_factory.email
    assert user.first_name == user_factory.first_name
    assert user.last_name == user_factory.last_name
    assert user.role == user_factory.role


@pytest.mark.asyncio
async def test_create_user_without_email(session: AsyncSession):
    user_factory = UserFactory(email=None)

    with pytest.raises(ValidationError) as e:
        await user_factory.create(session)


@pytest.mark.asyncio
async def test_create_user_without_first_name(session: AsyncSession):
    user_factory = UserFactory(first_name=None)

    with pytest.raises(ValidationError) as e:
        await user_factory.create(session)


@pytest.mark.asyncio
async def test_create_user_without_last_name(session: AsyncSession):
    user_factory = UserFactory(last_name=None)

    with pytest.raises(ValidationError) as e:
        await user_factory.create(session)


@pytest.mark.asyncio
async def test_update_user(session: AsyncSession):
    user_factory = UserFactory()
    user = await user_factory.create(session)

    # Add a small delay to ensure updated_at will be different from created_at
    await asyncio.sleep(0.01)

    user.email = "example@example.com"
    user.first_name = "First"
    user.last_name = "Last"
    user.role = RoleEnum.MANAGER

    session.add(user)
    await session.commit()
    await session.refresh(user)

    assert user.email == "example@example.com"
    assert user.first_name == "First"
    assert user.last_name == "Last"
    assert user.role == RoleEnum.MANAGER
    assert user.created_at < user.updated_at
