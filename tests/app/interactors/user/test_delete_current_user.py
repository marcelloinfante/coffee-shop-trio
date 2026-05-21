import pytest

from fastapi import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.interactors.user.delete_current_user import DeleteCurrentUser

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_delete_current_user(session: AsyncSession):
    user = await UserFactory().create(session)

    await DeleteCurrentUser.call(session=session, current_user=user)

    result = await session.get(User, user.id)

    assert result is None


@pytest.mark.asyncio
async def test_delete_current_user_does_not_affect_other_users(session: AsyncSession):
    user_to_delete = await UserFactory().create(session)
    other_user = await UserFactory().create(session)

    await DeleteCurrentUser.call(session=session, current_user=user_to_delete)

    deleted = await session.get(User, user_to_delete.id)
    remaining = await session.get(User, other_user.id)

    assert deleted is None
    assert remaining is not None
    assert remaining.id == other_user.id


@pytest.mark.asyncio
async def test_delete_current_user_without_current_user(session: AsyncSession):
    with pytest.raises(Exception):
        await DeleteCurrentUser.call(session=session, current_user=None)
