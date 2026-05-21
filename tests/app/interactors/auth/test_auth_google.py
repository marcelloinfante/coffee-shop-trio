import pytest

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.interactors.auth.google.auth_google import AuthGoogle
from app.models.user import AuthTypeEnum, GoogleAuth, User, UserSession

from tests.factories.user import UserFactory

_GOOGLE_USER = GoogleAuth(
    id="12345",
    email="test@test.com",
    given_name="Test",
    family_name="User",
)


class _MockResponse:
    def __init__(self, json_data, status_code=200):
        self._json_data = json_data
        self.status_code = status_code

    def json(self):
        return self._json_data


class _MockAsyncClient:
    async def __aenter__(self):
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        return None

    async def post(self, *args, **kwargs):
        return _MockResponse({"access_token": "google-access-token-123"})

    async def get(self, *args, **kwargs):
        return _MockResponse(_GOOGLE_USER.model_dump())


@pytest.mark.asyncio
async def test_auth_google_creates_new_user(session: AsyncSession, monkeypatch):
    monkeypatch.setattr(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        lambda: _MockAsyncClient(),
    )

    result = await AuthGoogle.call("oauth-code", session)

    statement = select(User).where(User.email == _GOOGLE_USER.email)
    user = (await session.exec(statement)).one()

    assert isinstance(result, UserSession)
    assert result.user.id == user.id
    assert result.user.email == _GOOGLE_USER.email
    assert result.user.first_name == _GOOGLE_USER.given_name
    assert result.user.last_name == _GOOGLE_USER.family_name
    assert user.auth_type == AuthTypeEnum.GOOGLE
    assert isinstance(result.access_token, str)
    assert len(result.access_token) > 0


@pytest.mark.asyncio
async def test_auth_google_reuses_existing_user(session: AsyncSession, monkeypatch):
    existing_user = await UserFactory(
        email=_GOOGLE_USER.email,
        first_name="Existing",
        last_name="Customer",
    ).create(session)

    monkeypatch.setattr(
        "app.interactors.auth.google.auth_google.httpx.AsyncClient",
        lambda: _MockAsyncClient(),
    )

    result = await AuthGoogle.call("oauth-code", session)

    statement = select(User).where(User.email == _GOOGLE_USER.email)
    users = (await session.exec(statement)).all()

    assert len(users) == 1
    assert users[0].id == existing_user.id
    assert result.user.id == existing_user.id
    assert result.user.email == existing_user.email
    assert isinstance(result.access_token, str)
    assert len(result.access_token) > 0
