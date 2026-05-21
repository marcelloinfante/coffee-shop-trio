from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.decorators.handle_http_exception import handle_http_exception


class DeleteCurrentUser:
    """Interactor for deleting the currently authenticated user.
    
    This interactor permanently removes the authenticated user from the database.
    """
    
    @classmethod
    @handle_http_exception
    async def call(cls, current_user: User, session: AsyncSession) -> None:
        """Delete the current user from the database.
        
        Args:
            current_user (User): The authenticated user to be deleted.
            session (AsyncSession): The database session for performing the operation.
            
        Returns:
            None
        """
        await session.delete(current_user)
        await session.commit()
