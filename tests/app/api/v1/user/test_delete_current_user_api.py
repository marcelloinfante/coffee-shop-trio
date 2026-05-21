import pytest

from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import User
from app.utils.create_access_token import create_access_token


@pytest.mark.asyncio
async def test_delete_current_user(client: AsyncClient, session: AsyncSession):
    created_user = await UserFactory().create(session)

    access_token = create_access_token(created_user)

    response = await client.delete(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )

    user = await session.get(User, created_user.id)

    assert user is None
    assert response.status_code == 200


@pytest.mark.asyncio
async def test_delete_current_user_does_not_affect_other_users(
    client: AsyncClient, session: AsyncSession
):
    user_to_delete = await UserFactory().create(session)
    other_user = await UserFactory().create(session)

    access_token = create_access_token(user_to_delete)

    response = await client.delete(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200

    remaining = await session.get(User, other_user.id)
    assert remaining is not None
    assert remaining.id == other_user.id


@pytest.mark.asyncio
async def test_delete_current_user_then_reuse_token(
    client: AsyncClient, session: AsyncSession
):
    user = await UserFactory().create(session)
    access_token = create_access_token(user)

    delete_response = await client.delete(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )
    assert delete_response.status_code == 200

    get_response = await client.get(
        "/user", headers={"Authorization": f"Bearer {access_token}"}
    )
    assert get_response.status_code == 401


@pytest.mark.asyncio
async def test_delete_user_without_token(client: AsyncClient):
    response = await client.delete("/user")

    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


@pytest.mark.asyncio
async def test_delete_user_with_invalid_token(client: AsyncClient):
    response = await client.delete(
        "/user", headers={"Authorization": "Bearer invalid.token.value"}
    )

    assert response.status_code == 401
