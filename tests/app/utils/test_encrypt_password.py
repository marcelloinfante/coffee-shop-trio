import pytest
from pwdlib import PasswordHash

from app.utils.encrypt_password import encrypt_password


@pytest.mark.asyncio
async def test_encrypt_password():
    password = "password"
    encrypted_password = encrypt_password(password)

    assert isinstance(encrypted_password, str)
    assert encrypted_password != password


@pytest.mark.asyncio
async def test_encrypt_password_without_password():
    with pytest.raises(Exception) as e:
        encrypt_password(None)


@pytest.mark.asyncio
async def test_encrypt_and_decrypt_password():
    password = "password"
    hashed_password = encrypt_password(password)

    password_hash = PasswordHash.recommended()
    assert password_hash.verify(password, hashed_password)


@pytest.mark.asyncio
async def test_encrypt_and_decrypt_with_invalid_password():
    password = "password"
    invalid_password = "invalid_password"

    hashed_password = encrypt_password(password)

    password_hash = PasswordHash.recommended()
    assert not password_hash.verify(invalid_password, hashed_password)
