import pytest

from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import UserSession


@pytest.mark.asyncio
async def test_login(client: AsyncClient, session: AsyncSession):
    user_factory = UserFactory()
    await user_factory.create(session)

    response = await client.post(
        "/auth/login",
        json={
            "email": user_factory.email,
            "password": user_factory.password,
        },
    )

    assert response.status_code == 200
    assert UserSession.model_validate(response.json())


@pytest.mark.asyncio
async def test_login_user_do_not_exists(client: AsyncClient):
    user = UserFactory()

    response = await client.post(
        "/auth/login",
        json={
            "email": user.email,
            "password": user.password,
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_wrong_password(client: AsyncClient, session: AsyncSession):
    user = UserFactory()
    await user.create(session)

    response = await client.post(
        "/auth/login",
        json={
            "email": user.email,
            "password": "wrong password",
        },
    )

    assert response.status_code == 401


@pytest.mark.asyncio
async def test_login_user_with_empty_username(client: AsyncClient):
    user = UserFactory()

    response = await client.post(
        "/auth/login",
        json={
            "email": None,
            "password": user.password,
        },
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_login_user_with_empty_password(client: AsyncClient):
    user = UserFactory()

    response = await client.post(
        "/auth/login",
        json={
            "email": user.email,
            "password": None,
        },
    )

    assert response.status_code == 422
