import pytest

from httpx import AsyncClient

from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import UserRead

from app.utils.create_access_token import create_access_token


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient, session: AsyncSession):
    user = await UserFactory().create(session)

    access_token = create_access_token(user.id)

    response = await client.get(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert UserRead(**response.json())


@pytest.mark.asyncio
async def test_get_current_user_without_token(client: AsyncClient):
    response = await client.get("/user")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}
