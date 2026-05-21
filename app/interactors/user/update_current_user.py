from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, UserUpdate
from app.decorators.handle_http_exception import handle_http_exception
from app.logger import get_logger

logger = get_logger(__name__)


class UpdateCurrentUser:
    """Interactor for updating the currently authenticated user's information.
    
    This interactor allows users to update their profile information by providing
    only the fields they want to change.
    """
    
    @classmethod
    @handle_http_exception
    async def call(
        cls, user: UserUpdate, session: AsyncSession, current_user: User
    ) -> User:
        """Update the current user's information.
        
        Args:
            user (UserUpdate): The user data to update, containing only the fields
                             that should be modified.
            session (AsyncSession): The database session for performing the operation.
            current_user (User): The authenticated user to be updated.
            
        Returns:
            User: The updated user object with refreshed data from the database.
        """
        user_data = user.model_dump(exclude_unset=True)

        logger.info(
            "Updating user id=%s: fields=%s",
            current_user.id,
            list(user_data.keys()),
        )
        for key, value in user_data.items():
            setattr(current_user, key, value)

        session.add(current_user)
        await session.commit()
        await session.refresh(current_user)

        logger.info("User id=%s updated successfully", current_user.id)
        return current_user
