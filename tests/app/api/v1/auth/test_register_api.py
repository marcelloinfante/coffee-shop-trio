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

    assert UserSession(**response.json())


@pytest.mark.asyncio
async def test_register_duplicated_email(client: AsyncClient, session: AsyncSession):
    user = UserFactory()
    await user.create(session)

    with pytest.raises(Exception) as e:
        await client.post("/auth/register", json=user.model_dump(by_alias=True))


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
