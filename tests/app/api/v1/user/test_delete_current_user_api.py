import pytest

from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import User
from app.utils.create_access_token import create_access_token


@pytest.mark.asyncio
async def test_delete_current_user(client: AsyncClient, session: AsyncSession):
    created_user = await UserFactory().create(session)

    access_token = create_access_token(created_user.id)

    response = await client.delete(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )

    user = await session.get(User, created_user.id)

    assert user is None

    assert response.status_code == 200


@pytest.mark.asyncio
async def test_delete_user_without_token(client: AsyncClient):
    response = await client.delete("/user")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
