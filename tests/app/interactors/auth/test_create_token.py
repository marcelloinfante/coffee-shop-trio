import pytest

from sqlmodel.ext.asyncio.session import AsyncSession
from fastapi import HTTPException

from app.models.user import UserToken
from app.interactors.auth.jwt.create_token import CreateToken

from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_create_token(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    result = await CreateToken.call(
        username=user_factory.email, password=user_factory.password, session=session
    )

    assert isinstance(result, UserToken)


@pytest.mark.asyncio
async def test_create_token_without_username(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    with pytest.raises(HTTPException) as e:
        await CreateToken.call(
            username=None, password=user_factory.password, session=session
        )

    assert "401: Incorrect username or password" == str(e.value)


@pytest.mark.asyncio
async def test_create_token_without_password(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    with pytest.raises(HTTPException) as e:
        await CreateToken.call(
            username=user_factory.email, password=None, session=session
        )

    assert "401: Incorrect username or password" == str(e.value)


@pytest.mark.asyncio
async def test_create_token_with_wrong_username(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    with pytest.raises(HTTPException) as e:
        await CreateToken.call(
            username="12345", password=user_factory.password, session=session
        )

    assert "401: Incorrect username or password" == str(e.value)


@pytest.mark.asyncio
async def test_create_token_with_wrong_password(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    with pytest.raises(HTTPException) as e:
        await CreateToken.call(
            username=user_factory.email, password="wrong_password", session=session
        )

    assert "401: Incorrect username or password" == str(e.value)


@pytest.mark.asyncio
async def test_create_token_returns_bearer_type(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    result = await CreateToken.call(
        username=user_factory.email, password=user_factory.password, session=session
    )

    assert result.token_type == "bearer"
    assert isinstance(result.access_token, str)
    assert len(result.access_token) > 0


@pytest.mark.asyncio
async def test_create_token_with_wrong_password(session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    with pytest.raises(HTTPException) as e:
        await CreateToken.call(
            username=user_factory.email, password="12345", session=session
        )

    assert "401: Incorrect username or password" == str(e.value)
