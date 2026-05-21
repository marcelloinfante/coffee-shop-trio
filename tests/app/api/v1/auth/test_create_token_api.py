import pytest

from sqlmodel.ext.asyncio.session import AsyncSession
from httpx import AsyncClient

from tests.factories.user import UserFactory

from app.models.user import UserToken


@pytest.mark.asyncio
async def test_create_token(client: AsyncClient, session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    response = await client.post(
        "/auth/token",
        data={
            "username": user_factory.email,
            "password": user_factory.password,
        },
    )

    assert response.status_code == 200
    token = UserToken(**response.json())
    assert token.token_type == "bearer"
    assert isinstance(token.access_token, str)
    assert len(token.access_token) > 0


@pytest.mark.asyncio
async def test_create_token_user_do_not_exists(client: AsyncClient):
    user = UserFactory()

    response = await client.post(
        "/auth/token",
        data={
            "username": user.email,
            "password": user.password,
        },
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect username or password"}


@pytest.mark.asyncio
async def test_create_token_wrong_password(client: AsyncClient, session: AsyncSession):
    user = UserFactory()
    await user.create(session)

    response = await client.post(
        "/auth/token",
        data={
            "username": user.email,
            "password": "wrong password",
        },
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Incorrect username or password"}


@pytest.mark.asyncio
async def test_create_token_user_with_empty_username(client: AsyncClient):
    user = UserFactory()

    response = await client.post(
        "/auth/token",
        data={
            "username": None,
            "password": user.password,
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_token_user_with_empty_password(client: AsyncClient):
    user = UserFactory()

    response = await client.post(
        "/auth/token",
        data={
            "username": user.email,
            "password": None,
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_create_token_response_has_bearer_type(
    client: AsyncClient, session: AsyncSession
):
    user_factory = UserFactory()
    await user_factory.create(session)

    response = await client.post(
        "/auth/token",
        data={
            "username": user_factory.email,
            "password": user_factory.password,
        },
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
