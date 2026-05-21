import pytest

from httpx import AsyncClient

from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import UserRead

from app.utils.create_access_token import create_access_token


@pytest.mark.asyncio
async def test_get_current_user(client: AsyncClient, session: AsyncSession):
    user = await UserFactory().create(session)

    access_token = create_access_token(user)

    response = await client.get(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert UserRead(**response.json())


@pytest.mark.asyncio
async def test_get_current_user_response_body(
    client: AsyncClient, session: AsyncSession
):
    user = await UserFactory().create(session)

    access_token = create_access_token(user)

    response = await client.get(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )

    body = response.json()

    assert response.status_code == 200
    assert body["email"] == user.email
    assert body["firstName"] == user.first_name
    assert body["lastName"] == user.last_name
    assert body["id"] == str(user.id)


@pytest.mark.asyncio
async def test_get_current_user_without_token(client: AsyncClient):
    response = await client.get("/user")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


@pytest.mark.asyncio
async def test_get_current_user_with_invalid_token(client: AsyncClient):
    response = await client.get(
        "/user", headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401
