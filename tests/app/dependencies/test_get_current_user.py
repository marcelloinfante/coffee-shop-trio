import pytest

import datetime
from jose import jwt

from fastapi.exceptions import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.dependencies.get_current_user import get_current_user
from app.utils.create_access_token import create_access_token

from app.models.user import User

from tests.factories.user import UserFactory

from app.config import settings


@pytest.mark.asyncio
async def test_get_current_user(session: AsyncSession):
    created_user = await UserFactory().create(session)

    token = create_access_token(created_user.id)

    user = await get_current_user(session, token)

    assert User.model_validate(user)


@pytest.mark.asyncio
async def test_get_current_user_with_expired_token(session: AsyncSession):
    created_user = await UserFactory().create(session)

    expire = datetime.datetime.now(datetime.UTC) - datetime.timedelta(minutes=10)

    to_encode = {"sub": str(created_user.id), "exp": expire}

    token = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.hash_algorithm
    )

    with pytest.raises(HTTPException):
        await get_current_user(session, token)


@pytest.mark.asyncio
async def test_get_current_user_with_invalid_token(session: AsyncSession):
    with pytest.raises(HTTPException):
        await get_current_user(session, "invalid_token")


@pytest.mark.asyncio
async def test_get_current_user_with_invalid_user(session: AsyncSession):
    created_user = await UserFactory().create(session)

    token = create_access_token(created_user.id)

    await session.delete(created_user)
    await session.commit()

    with pytest.raises(HTTPException):
        await get_current_user(session, token)


@pytest.mark.asyncio
async def test_get_current_user_without_user_id(session: AsyncSession):
    token = create_access_token("4620d19b-f086-4fdd-a4c3-f1daa2a99317")

    with pytest.raises(HTTPException):
        await get_current_user(session, token)
