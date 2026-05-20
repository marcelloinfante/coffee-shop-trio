import pytest

from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import UserRead
from app.utils.create_access_token import create_access_token


@pytest.mark.asyncio
async def test_update_current_user(client: AsyncClient, session: AsyncSession):
    user = await UserFactory().create(session)

    access_token = create_access_token(user.id)

    response = await client.put(
        "/user",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "firstName": "new_first_name",
            "lastName": "new_last_name",
        },
    )

    assert response.status_code == 200
    assert response.json()["firstName"] == "new_first_name"
    assert response.json()["lastName"] == "new_last_name"


@pytest.mark.asyncio
async def test_update_current_user_email(client: AsyncClient, session: AsyncSession):
    user = await UserFactory().create(session)

    access_token = create_access_token(user.id)

    response = await client.put(
        "/user",
        headers={"Authorization": f"Bearer {access_token}"},
        json={"email": "new@email.com"},
    )

    assert response.status_code == 200
    assert response.json()["email"] == user.email


@pytest.mark.asyncio
async def test_update_current_user_without_token(client: AsyncClient):
    response = await client.put("/user", json={"first_name": "new_first_name"})

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


@pytest.mark.asyncio
async def test_update_current_user_without_payload(
    client: AsyncClient, session: AsyncSession
):
    user = await UserFactory().create(session)

    access_token = create_access_token(user.id)

    response = await client.put(
        "/user",
        headers={"Authorization": f"Bearer {access_token}"},
    )

    assert response.status_code == 422


@pytest.mark.asyncio
async def test_update_current_empty_payload(client: AsyncClient, session: AsyncSession):
    user = await UserFactory().create(session)

    access_token = create_access_token(user.id)

    response = await client.put(
        "/user",
        headers={"Authorization": f"Bearer {access_token}"},
        json={},
    )

    assert response.status_code == 200
    assert UserRead.model_validate(response.json()) == UserRead.model_validate(user)
