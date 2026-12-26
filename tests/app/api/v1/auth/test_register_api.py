import pytest

from httpx import AsyncClient

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import User, UserSession


@pytest.mark.asyncio
async def test_register(client: AsyncClient, session: AsyncSession):
    user = UserFactory()
    response = await client.post("/auth/register", json=user.model_dump(by_alias=True))

    statement = select(User).where(User.email == user.email)
    result = await session.exec(statement)
    user_db = result.one()

    assert user_db
    assert user_db.email == user.email

    assert response.status_code == 201

    session_data = UserSession.model_validate(response.json())
    assert session_data.user.email == user.email
    assert session_data.user.first_name == user.first_name
    assert session_data.user.last_name == user.last_name
    assert isinstance(session_data.access_token, str)
    assert len(session_data.access_token) > 0


@pytest.mark.asyncio
async def test_register_duplicated_email(client: AsyncClient, session: AsyncSession):
    user = UserFactory()
    await user.create(session)

    response = await client.post("/auth/register", json=user.model_dump(by_alias=True))

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_register_without_email(client: AsyncClient):
    user = UserFactory(email=None)

    response = await client.post("/auth/register", json=user.model_dump(by_alias=True))

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_without_first_name(client: AsyncClient):
    user = UserFactory(first_name=None)

    response = await client.post("/auth/register", json=user.model_dump(by_alias=True))

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_without_last_name(client: AsyncClient):
    user = UserFactory(last_name=None)

    response = await client.post("/auth/register", json=user.model_dump(by_alias=True))

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_register_without_password(client: AsyncClient):
    user = UserFactory(password=None)

    response = await client.post("/auth/register", json=user.model_dump(by_alias=True))

    assert response.status_code == 422
