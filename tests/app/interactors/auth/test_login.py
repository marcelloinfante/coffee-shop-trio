import pytest

from fastapi import HTTPException
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import UserLogin, UserRead, UserSession
from app.interactors.auth.jwt.login import Login

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_login(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    user_login = UserLogin(email=user_factory.email, password=user_factory.password)
    result = await Login.call(user=user_login, session=session)

    assert isinstance(result, UserSession)
    assert isinstance(result.user, UserRead)
    assert isinstance(result.access_token, str)
    assert len(result.access_token) > 0


@pytest.mark.asyncio
async def test_login_returns_correct_user_fields(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    user_login = UserLogin(email=user_factory.email, password=user_factory.password)
    result = await Login.call(user=user_login, session=session)

    assert result.user.email == user_factory.email
    assert result.user.first_name == user_factory.first_name
    assert result.user.last_name == user_factory.last_name


@pytest.mark.asyncio
async def test_login_user_not_found(session: AsyncSession):
    user_factory = UserFactory()

    user_login = UserLogin(email=user_factory.email, password=user_factory.password)

    with pytest.raises(HTTPException) as exc_info:
        await Login.call(user=user_login, session=session)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Incorrect username or password"


@pytest.mark.asyncio
async def test_login_wrong_password(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    user_login = UserLogin(email=user_factory.email, password="wrong_password")

    with pytest.raises(HTTPException) as exc_info:
        await Login.call(user=user_login, session=session)

    assert exc_info.value.status_code == 401
    assert exc_info.value.detail == "Incorrect username or password"


@pytest.mark.asyncio
async def test_login_different_users_get_different_tokens(session: AsyncSession):
    user_factory_1 = UserFactory()
    user_factory_2 = UserFactory()
    await user_factory_1.create(session)
    await user_factory_2.create(session)

    result_1 = await Login.call(
        user=UserLogin(email=user_factory_1.email, password=user_factory_1.password),
        session=session,
    )
    result_2 = await Login.call(
        user=UserLogin(email=user_factory_2.email, password=user_factory_2.password),
        session=session,
    )

    assert result_1.access_token != result_2.access_token
