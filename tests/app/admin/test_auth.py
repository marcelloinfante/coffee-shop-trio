from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

import pytest
from jose import JWTError
from sqlmodel.ext.asyncio.session import AsyncSession

import app.admin.auth as admin_auth_module
from app.admin.auth import AdminAuth
from app.models.user import RoleEnum
from app.utils.create_access_token import create_access_token
from tests.factories.user import UserFactory


class RequestStub:
    def __init__(self, form_data: dict[str, str] | None = None):
        self._form_data = form_data or {}
        self.session: dict[str, str] = {}

    async def form(self) -> dict[str, str]:
        return self._form_data


def session_factory(session: object):
    async def _get_session():
        yield session

    return _get_session


@pytest.mark.asyncio
async def test_admin_auth_login_stores_access_token_for_manager(monkeypatch):
    request = RequestStub({"username": "manager@example.com", "password": "secret"})
    auth = AdminAuth(secret_key="test-secret")
    fake_session = object()
    login_response = SimpleNamespace(
        user=SimpleNamespace(role=RoleEnum.MANAGER),
        access_token="access-token",
    )

    monkeypatch.setattr(admin_auth_module, "get_session", session_factory(fake_session))
    login_call = AsyncMock(return_value=login_response)
    monkeypatch.setattr(admin_auth_module.Login, "call", login_call)

    result = await auth.login(request)

    assert result is True
    assert request.session == {"access_token": "access-token"}
    login_call.assert_awaited_once()


@pytest.mark.asyncio
async def test_admin_auth_login_rejects_non_manager(monkeypatch):
    request = RequestStub({"username": "customer@example.com", "password": "secret"})
    auth = AdminAuth(secret_key="test-secret")
    fake_session = object()
    login_response = SimpleNamespace(
        user=SimpleNamespace(role=RoleEnum.CUSTOMER),
        access_token="access-token",
    )

    monkeypatch.setattr(admin_auth_module, "get_session", session_factory(fake_session))
    monkeypatch.setattr(
        admin_auth_module.Login,
        "call",
        AsyncMock(return_value=login_response),
    )

    result = await auth.login(request)

    assert result is False
    assert request.session == {}


@pytest.mark.asyncio
async def test_admin_auth_logout_clears_session():
    request = RequestStub()
    request.session["access_token"] = "access-token"
    auth = AdminAuth(secret_key="test-secret")

    result = await auth.logout(request)

    assert result is True
    assert request.session == {}


@pytest.mark.asyncio
async def test_admin_auth_authenticate_rejects_missing_token():
    request = RequestStub()
    auth = AdminAuth(secret_key="test-secret")

    result = await auth.authenticate(request)

    assert result is False


@pytest.mark.asyncio
async def test_admin_auth_authenticate_rejects_invalid_token(monkeypatch):
    request = RequestStub()
    request.session["access_token"] = "invalid-token"
    auth = AdminAuth(secret_key="test-secret")

    def raise_jwt_error(token: str):
        raise JWTError(token)

    monkeypatch.setattr(admin_auth_module, "decode_access_token", raise_jwt_error)

    result = await auth.authenticate(request)

    assert result is False


@pytest.mark.asyncio
async def test_admin_auth_authenticate_rejects_missing_user(
    session: AsyncSession, monkeypatch
):
    request = RequestStub()
    request.session["access_token"] = create_access_token(
        SimpleNamespace(id=uuid4(), role=RoleEnum.MANAGER)
    )
    auth = AdminAuth(secret_key="test-secret")

    monkeypatch.setattr(admin_auth_module, "get_session", session_factory(session))

    result = await auth.authenticate(request)

    assert result is False


@pytest.mark.asyncio
async def test_admin_auth_authenticate_rejects_non_manager_user(
    session: AsyncSession, monkeypatch
):
    customer = await UserFactory(role=RoleEnum.CUSTOMER).create(session)
    request = RequestStub()
    request.session["access_token"] = create_access_token(customer)
    auth = AdminAuth(secret_key="test-secret")

    monkeypatch.setattr(admin_auth_module, "get_session", session_factory(session))

    result = await auth.authenticate(request)

    assert result is False


@pytest.mark.asyncio
async def test_admin_auth_authenticate_accepts_manager_user(
    session: AsyncSession, monkeypatch
):
    manager = await UserFactory(role=RoleEnum.MANAGER).create(session)
    request = RequestStub()
    request.session["access_token"] = create_access_token(manager)
    auth = AdminAuth(secret_key="test-secret")

    monkeypatch.setattr(admin_auth_module, "get_session", session_factory(session))

    result = await auth.authenticate(request)

    assert result is True
