from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserUpdate
from app.decorators.handle_http_exception import handle_http_exception


class UpdateCurrentUser:
    @classmethod
    @handle_http_exception
    async def call(
        cls, user: UserUpdate, session: AsyncSession, current_user: User
    ) -> User:
        user_data = user.model_dump(exclude_unset=True)

        for key, value in user_data.items():
            setattr(current_user, key, value)

        session.add(current_user)
        await session.commit()
        await session.refresh(current_user)

        return current_user
