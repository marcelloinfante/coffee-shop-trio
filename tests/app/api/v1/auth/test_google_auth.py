import pytest
from pytest_mock import MockerFixture

from httpx import AsyncClient

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.user import UserFactory

from app.models.user import User, UserSession, GoogleLogin, GoogleAuth

_GOOGLE_USER = GoogleAuth(
    id="12345",
    email="test@test.com",
    given_name="Test",
    family_name="Test",
)


class _MockResponse:
    def __init__(self, json_data, status_code=200):
        self._json_data = json_data
        self.status_code = status_code

    def json(self):
        return self._json_data


class _MockAsyncClient:
    """Simulates a successful Google OAuth exchange."""

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

    async def post(self, *args, **kwargs):
        return _MockResponse({"access_token": "google-access-token-123"})

    async def get(self, *args, **kwargs):
        return _MockResponse(_GOOGLE_USER.model_dump())


class _MockAsyncClientTokenFail:
    """Simulates a failed Google token exchange."""

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

    async def post(self, *args, **kwargs):
        return _MockResponse({}, status_code=400)

    async def get(self, *args, **kwargs):
        return _MockResponse({})


class _MockAsyncClientUserInfoFail:
    """Simulates a failed Google user-info fetch."""

    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass

    async def post(self, *args, **kwargs):
        return _MockResponse({"access_token": "google-access-token-123"})

    async def get(self, *args, **kwargs):
        return _MockResponse({}, status_code=400)


@pytest.mark.asyncio
async def test_google_auth_login(client: AsyncClient):
    response = await client.get("/auth/google/login")

    assert response.status_code == 200
    assert GoogleLogin.model_validate(response.json())


@pytest.mark.asyncio
async def test_google_auth_login_contains_url(client: AsyncClient):
    response = await client.get("/auth/google/login")

    assert response.status_code == 200
    body = response.json()
    assert "url" in body
    assert "accounts.google.com" in body["url"]


@pytest.mark.asyncio
async def test_google_auth_new_user(
    client: AsyncClient, session: AsyncSession, mocker: MockerFixture
):
    mocker.patch(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        return_value=_MockAsyncClient(),
    )

    response = await client.get("/auth/google", params={"code": "123456789"})

    statement = select(User).where(User.email == "test@test.com")
    result = await session.exec(statement)
    user_db = result.one()

    assert user_db
    assert user_db.email == "test@test.com"
    assert user_db.first_name == "Test"
    assert user_db.last_name == "Test"

    assert response.status_code == 200
    session_data = UserSession.model_validate(response.json())
    assert session_data.user.email == "test@test.com"
    assert isinstance(session_data.access_token, str)
    assert len(session_data.access_token) > 0


@pytest.mark.asyncio
async def test_google_auth_old_user(
    client: AsyncClient, session: AsyncSession, mocker: MockerFixture
):
    user_factory = UserFactory(email="test@test.com")
    await user_factory.create(session)

    mocker.patch(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        return_value=_MockAsyncClient(),
    )

    response = await client.get("/auth/google", params={"code": "123456789"})

    statement = select(User).where(User.email == "test@test.com")
    result = await session.exec(statement)
    user_db = result.one()

    assert user_db
    assert user_db.email == "test@test.com"

    assert response.status_code == 200
    session_data = UserSession.model_validate(response.json())
    assert session_data.user.email == "test@test.com"
    assert isinstance(session_data.access_token, str)


@pytest.mark.asyncio
async def test_google_auth_old_user_does_not_duplicate(
    client: AsyncClient, session: AsyncSession, mocker: MockerFixture
):
    user_factory = UserFactory(email="test@test.com")
    await user_factory.create(session)

    mocker.patch(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        return_value=_MockAsyncClient(),
    )

    await client.get("/auth/google", params={"code": "123456789"})

    statement = select(User).where(User.email == "test@test.com")
    result = await session.exec(statement)
    users = result.all()

    assert len(users) == 1


@pytest.mark.asyncio
async def test_google_auth_failed_token_fetch(
    client: AsyncClient, mocker: MockerFixture
):
    mocker.patch(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        return_value=_MockAsyncClientTokenFail(),
    )

    response = await client.get("/auth/google", params={"code": "bad-code"})

    assert response.status_code == 400


@pytest.mark.asyncio
async def test_google_auth_failed_user_info_fetch(
    client: AsyncClient, mocker: MockerFixture
):
    mocker.patch(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        return_value=_MockAsyncClientUserInfoFail(),
    )

    response = await client.get("/auth/google", params={"code": "some-code"})

    assert response.status_code == 400
