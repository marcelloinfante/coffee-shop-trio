from unittest.mock import Mock

import pytest

import app.admin.user as user_admin_module
from app.admin.user import UserAdmin


@pytest.mark.asyncio
async def test_user_admin_on_model_change_hashes_password_on_create(monkeypatch):
    admin_view = object.__new__(UserAdmin)
    data = {"hashed_password": "plain-password"}
    encrypt_password = Mock(return_value="hashed-password")

    monkeypatch.setattr(user_admin_module, "encrypt_password", encrypt_password)

    await admin_view.on_model_change(data, model=None, is_created=True, request=None)

    assert data["hashed_password"] == "hashed-password"
    encrypt_password.assert_called_once_with("plain-password")


@pytest.mark.asyncio
async def test_user_admin_on_model_change_skips_hashing_on_update(monkeypatch):
    admin_view = object.__new__(UserAdmin)
    data = {"hashed_password": "existing-hash"}
    encrypt_password = Mock(return_value="new-hash")

    monkeypatch.setattr(user_admin_module, "encrypt_password", encrypt_password)

    await admin_view.on_model_change(data, model=None, is_created=False, request=None)

    assert data["hashed_password"] == "existing-hash"
    encrypt_password.assert_not_called()
