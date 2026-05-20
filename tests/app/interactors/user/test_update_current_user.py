import pytest

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserUpdate
from app.interactors.user.update_current_user import UpdateCurrentUser

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_update_current_user(session: AsyncSession):
    user_factory = UserFactory()
    user = await user_factory.create(session)

    user_update_factory = UserFactory(
        first_name="ALKDSJFIOAJER", last_name="KSJIRRRTBGDF"
    )
    user_update = UserUpdate.model_validate(user_update_factory)

    result = await UpdateCurrentUser.call(
        user=user_update, session=session, current_user=user
    )

    assert isinstance(result, User)

    assert result.id == user.id
    assert result.email == user.email
    assert result.last_name == user_update.last_name
    assert result.first_name == user_update.first_name

    assert user_factory.last_name != user_update.last_name
    assert user_factory.first_name != user_update.first_name


@pytest.mark.asyncio
async def test_update_current_user_without_user(session: AsyncSession):
    user_factory = UserFactory()
    user = await user_factory.create(session)

    with pytest.raises(Exception) as e:
        await UpdateCurrentUser.call(user=None, session=session, current_user=user)


@pytest.mark.asyncio
async def test_update_current_user_without_user(session: AsyncSession):
    user_factory = UserFactory()
    with pytest.raises(Exception) as e:
        await UpdateCurrentUser.call(
            user=user_factory, session=session, current_user=None
        )
