from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.decorators.handle_http_exception import handle_http_exception


class DeleteCurrentUser:
    @classmethod
    @handle_http_exception
    async def call(cls, current_user: User, session: AsyncSession) -> None:
        await session.delete(current_user)
        await session.commit()
