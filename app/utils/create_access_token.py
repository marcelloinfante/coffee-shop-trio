import datetime
from jose import jwt

from app.config import settings
from app.models.user import User


def create_access_token(
    user: User, expire_minutes: int = settings.access_token_expire_minutes
) -> str:
    expire = datetime.datetime.now(datetime.UTC) + datetime.timedelta(
        minutes=expire_minutes
    )

    to_encode = {"sub": str(user.id), "exp": expire, "role": user.role()}
    access_token = jwt.encode(
        to_encode, settings.secret_key, algorithm=settings.hash_algorithm
    )

    return access_token
