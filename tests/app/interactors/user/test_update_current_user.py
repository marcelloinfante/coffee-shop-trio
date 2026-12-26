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
async def test_update_current_user_only_first_name(session: AsyncSession):
    user = await UserFactory().create(session)
    original_last_name = user.last_name

    user_update = UserUpdate(first_name="OnlyFirstUpdated")

    result = await UpdateCurrentUser.call(
        user=user_update, session=session, current_user=user
    )

    assert result.first_name == "OnlyFirstUpdated"
    assert result.last_name == original_last_name
    assert result.id == user.id


@pytest.mark.asyncio
async def test_update_current_user_only_last_name(session: AsyncSession):
    user = await UserFactory().create(session)
    original_first_name = user.first_name

    user_update = UserUpdate(last_name="OnlyLastUpdated")

    result = await UpdateCurrentUser.call(
        user=user_update, session=session, current_user=user
    )

    assert result.last_name == "OnlyLastUpdated"
    assert result.first_name == original_first_name
    assert result.id == user.id


@pytest.mark.asyncio
async def test_update_current_user_empty_payload(session: AsyncSession):
    user = await UserFactory().create(session)
    original_first_name = user.first_name
    original_last_name = user.last_name

    user_update = UserUpdate()

    result = await UpdateCurrentUser.call(
        user=user_update, session=session, current_user=user
    )

    assert result.first_name == original_first_name
    assert result.last_name == original_last_name


@pytest.mark.asyncio
async def test_update_current_user_does_not_change_email(session: AsyncSession):
    user = await UserFactory().create(session)
    original_email = user.email

    user_update = UserUpdate(first_name="NewFirst")

    result = await UpdateCurrentUser.call(
        user=user_update, session=session, current_user=user
    )

    assert result.email == original_email


@pytest.mark.asyncio
async def test_update_current_user_without_user_payload(session: AsyncSession):
    user = await UserFactory().create(session)

    with pytest.raises(Exception):
        await UpdateCurrentUser.call(user=None, session=session, current_user=user)


@pytest.mark.asyncio
async def test_update_current_user_without_current_user(session: AsyncSession):
    user_factory = UserFactory()
    with pytest.raises(Exception):
        await UpdateCurrentUser.call(
            user=user_factory, session=session, current_user=None
        )
