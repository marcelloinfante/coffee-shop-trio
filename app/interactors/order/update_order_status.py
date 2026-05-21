import httpx

from uuid import UUID

from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.models.order import Order, OrderUpdate
from app.models.status import get_status

from app.decorators.handle_http_exception import handle_http_exception
from app.logger import get_logger

logger = get_logger(__name__)


class UpdateOrderStatus:
    """Interactor for updating an order's status.
    
    This interactor handles order status updates with validation of status transitions
    and sends notifications to external services when the status changes.
    """
    
    @classmethod
    @handle_http_exception
    async def call(
        cls,
        order_id: UUID,
        order_update: OrderUpdate,
        session: AsyncSession,
        current_user: User,
        httpx_client: httpx.AsyncClient,
    ) -> Order:
        """Update an order's status with validation and notification.
        
        Args:
            order_id (UUID): The unique identifier of the order to update.
            order_update (OrderUpdate): The update data containing the new status.
            session (AsyncSession): The database session for performing operations.
            current_user (User): The authenticated user updating the order.
            httpx_client (httpx.AsyncClient): HTTP client for sending notifications.
            
        Returns:
            Order: The updated order object.
            
        Raises:
            HTTPException: If order not found (404), invalid status transition (400),
                         or notification service unavailable (503).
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

        order_status = get_status(order.status)

        if not order_status.validate_next_status(order_update.status):
            logger.warning(
                "Invalid status transition for order id=%s: %s -> %s",
                order_id,
                order.status,
                order_update.status,
            )
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status transition from {order.status} to {order_update.status}",
            )

        logger.info(
            "Sending notification for order id=%s, status=%s",
            order_id,
            order.status.value,
        )
        try:
            response = await httpx_client.post(
                "https://challenge.trio.dev/api/v1/notification",
                json={"status": order.status.value},
            )
            response.raise_for_status()

            logger.info("Notification sent: status=%s", response.status_code)
            logger.debug(
                "Notification response headers=%s body=%s",
                dict(response.headers),
                response.text,
            )
        except Exception:
            logger.error("Failed to send notification for order id=%s", order_id)
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to send notification",
            )

        prev_status = order.status
        order.status = order_update.status

        session.add(order)
        await session.commit()
        await session.refresh(order)

        logger.info(
            "Order id=%s status updated: %s -> %s",
            order.id,
            prev_status,
            order.status,
        )
        return order
