import pytest

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserRead, UserRegister

from app.interactors.auth.jwt.register import Register

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_register(session: AsyncSession):
    user_factory = UserFactory()
    user = UserRegister.model_validate(user_factory)

    result = await Register.call(user=user, session=session)
    user = await session.get(User, result.user.id)

    assert result.user.id == user.id
    assert result.user.email == user.email
    assert result.user.first_name == user.first_name
    assert result.user.last_name == user.last_name
    assert result.user.created_at == user.created_at
    assert result.user.updated_at == user.updated_at
    assert isinstance(result.user, UserRead)
    assert isinstance(result.access_token, str)


@pytest.mark.asyncio
async def test_register_without_user_email(session: AsyncSession):
    user_factory = UserFactory(email=None)

    with pytest.raises(Exception) as e:
        await Register.call(user=user_factory, session=session)


@pytest.mark.asyncio
async def test_register_without_user_first_name(session: AsyncSession):
    user_factory = UserFactory(first_name=None)

    with pytest.raises(Exception) as e:
        await Register.call(user=user_factory, session=session)


@pytest.mark.asyncio
async def test_register_without_user_last_name(session: AsyncSession):
    user_factory = UserFactory(last_name=None)

    with pytest.raises(Exception) as e:
        await Register.call(user=user_factory, session=session)


@pytest.mark.asyncio
async def test_register_without_user_password(session: AsyncSession):
    user_factory = UserFactory(password=None)

    with pytest.raises(Exception) as e:
        await Register.call(user=user_factory, session=session)
