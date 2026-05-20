import pytest
from pytest_mock import MockerFixture

from httpx import AsyncClient

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import User, UserSession, GoogleLogin, GoogleAuth


@pytest.mark.asyncio
async def test_google_auth_login(client: AsyncClient):
    response = await client.get("/auth/google/login")

    assert response.status_code == 200

    assert GoogleLogin.model_validate(response.json())


@pytest.mark.asyncio
async def test_google_auth_new_user(
    client: AsyncClient, session: AsyncSession, mocker: MockerFixture
):
    class MockResponse:
        def __init__(self, json_data, status_code=200):
            self._json_data = json_data
            self.status_code = status_code

        def json(self):
            return self._json_data

    class MockAsyncClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

        async def post(self, *args, **kwargs):
            return MockResponse({"access_token": "123456789"})

        async def get(self, *args, **kwargs):
            return MockResponse(
                GoogleAuth(
                    id="12345",
                    email="test@test.com",
                    given_name="Test",
                    family_name="Test",
                ).model_dump()
            )

    mocker.patch(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        return_value=MockAsyncClient(),
    )

    response = await client.get("/auth/google", params={"code": "123456789"})

    statement = select(User).where(User.email == "test@test.com")
    result = await session.exec(statement)

    user_db = result.one()

    assert user_db
    assert user_db.email == "test@test.com"

    assert response.status_code == 200

    assert UserSession(**response.json())


@pytest.mark.asyncio
async def test_google_auth_old_user(
    client: AsyncClient, session: AsyncSession, mocker: MockerFixture
):
    user_factory = UserFactory(email="test@test.com")
    await user_factory.create(session)

    class MockResponse:
        def __init__(self, json_data, status_code=200):
            self._json_data = json_data
            self.status_code = status_code

        def json(self):
            return self._json_data

    class MockAsyncClient:
        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc_val, exc_tb):
            pass

        async def post(self, *args, **kwargs):
            return MockResponse({"access_token": "123456789"})

        async def get(self, *args, **kwargs):
            return MockResponse(
                GoogleAuth(
                    id="12345",
                    email="test@test.com",
                    given_name="Test",
                    family_name="Test",
                ).model_dump()
            )

    mocker.patch(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        return_value=MockAsyncClient(),
    )

    response = await client.get("/auth/google", params={"code": "123456789"})

    statement = select(User).where(User.email == "test@test.com")
    result = await session.exec(statement)

    user_db = result.one()

    assert user_db
    assert user_db.email == "test@test.com"

    assert response.status_code == 200

    assert UserSession(**response.json())
