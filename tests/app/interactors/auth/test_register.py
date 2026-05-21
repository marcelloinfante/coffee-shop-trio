import pytest

from fastapi import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserRead, UserRegister, UserSession

from app.interactors.auth.jwt.register import Register

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_register(session: AsyncSession):
    user_factory = UserFactory()
    user = UserRegister.model_validate(user_factory)

    result = await Register.call(user=user, session=session)
    user_db = await session.get(User, result.user.id)

    assert result.user.id == user_db.id
    assert result.user.email == user_db.email
    assert result.user.first_name == user_db.first_name
    assert result.user.last_name == user_db.last_name
    assert result.user.created_at == user_db.created_at
    assert result.user.updated_at == user_db.updated_at
    assert isinstance(result.user, UserRead)
    assert isinstance(result.access_token, str)
    assert len(result.access_token) > 0


@pytest.mark.asyncio
async def test_register_returns_user_session(session: AsyncSession):
    user_factory = UserFactory()
    user = UserRegister.model_validate(user_factory)

    result = await Register.call(user=user, session=session)

    assert isinstance(result, UserSession)
    assert result.user.email == user_factory.email
    assert result.user.first_name == user_factory.first_name
    assert result.user.last_name == user_factory.last_name


@pytest.mark.asyncio
async def test_register_duplicate_email(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    user = UserRegister.model_validate(user_factory)

    with pytest.raises(HTTPException) as exc_info:
        await Register.call(user=user, session=session)

    assert exc_info.value.status_code == 400


@pytest.mark.asyncio
async def test_register_without_user_email(session: AsyncSession):
    user_factory = UserFactory(email=None)

    with pytest.raises(Exception):
        await Register.call(user=user_factory, session=session)


@pytest.mark.asyncio
async def test_register_without_user_first_name(session: AsyncSession):
    user_factory = UserFactory(first_name=None)

    with pytest.raises(Exception):
        await Register.call(user=user_factory, session=session)


@pytest.mark.asyncio
async def test_register_without_user_last_name(session: AsyncSession):
    user_factory = UserFactory(last_name=None)

    with pytest.raises(Exception):
        await Register.call(user=user_factory, session=session)


@pytest.mark.asyncio
async def test_register_without_user_password(session: AsyncSession):
    user_factory = UserFactory(password=None)

    with pytest.raises(Exception):
        await Register.call(user=user_factory, session=session)
