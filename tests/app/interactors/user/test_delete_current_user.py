import pytest

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.interactors.user.delete_current_user import DeleteCurrentUser

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_delete_current_user(session: AsyncSession):
    user_factory = UserFactory()
    user = await user_factory.create(session)

    await DeleteCurrentUser.call(session=session, current_user=user)

    result = await session.get(User, user.id)

    assert result == None


@pytest.mark.asyncio
async def test_delete_current_user_without_user(session: AsyncSession):
    with pytest.raises(Exception) as e:
        await DeleteCurrentUser.call(session=session, current_user=None)
