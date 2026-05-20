from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserRegister, UserSession

from app.utils.encrypt_password import encrypt_password
from app.utils.create_access_token import create_access_token
from app.decorators.handle_http_exception import handle_http_exception


class Register:
    @classmethod
    @handle_http_exception
    async def call(cls, user: UserRegister, session: AsyncSession) -> UserSession:
        hashed_password = encrypt_password(user.password)

        user: dict = user.model_dump(exclude={"password"})
        user.update({"hashed_password": hashed_password})

        user: User = User.model_validate(user)

        session.add(user)
        await session.commit()
        await session.refresh(user)

        access_token = create_access_token(user.id)

        return UserSession(user=user, access_token=access_token)
