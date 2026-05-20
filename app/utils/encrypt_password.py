from pwdlib import PasswordHash


def encrypt_password(password: str) -> str:
    password_hash = PasswordHash.recommended()
    return password_hash.hash(password)
