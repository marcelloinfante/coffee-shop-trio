from uuid import UUID

from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.models.order import Order

from app.decorators.handle_http_exception import handle_http_exception
from app.logger import get_logger

logger = get_logger(__name__)


class GetOrder:
    """Interactor for retrieving a specific order.
    
    This interactor fetches an order by ID and ensures the order belongs to
    the currently authenticated user.
    """
    
    @classmethod
    @handle_http_exception
    async def call(
        cls, order_id: UUID, session: AsyncSession, current_user: User
    ) -> Order:
        """Retrieve a specific order for the current user.
        
        Args:
            order_id (UUID): The unique identifier of the order to retrieve.
            session (AsyncSession): The database session for performing the query.
            current_user (User): The authenticated user requesting the order.
            
        Returns:
            Order: The requested order object.
            
        Raises:
            HTTPException: If the order is not found or doesn't belong to the user (404).
        """
        stmt = (
            select(Order)
            .where(Order.user_id == current_user.id)
            .where(Order.id == order_id)
        )
        result = await session.exec(stmt)
        order = result.first()

        if not order:
            logger.warning(
                "Order id=%s not found for user id=%s", order_id, current_user.id
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order with id {order_id} not found",
            )

        logger.debug("Order id=%s fetched for user id=%s", order.id, current_user.id)
        return order
