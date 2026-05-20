import httpx

from uuid import UUID

from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.models.order import Order, OrderUpdate
from app.models.status import get_status

from app.decorators.handle_http_exception import handle_http_exception


class UpdateOrderStatus:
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
        stmt = (
            select(Order)
            .where(Order.user_id == current_user.id)
            .where(Order.id == order_id)
        )
        result = await session.exec(stmt)
        order = result.first()

        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Order with id {order_id} not found",
            )

        order_status = get_status(order.status)

        if not order_status.validate_next_status(order_update.status):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid status transition from {order.status} to {order_update.status}",
            )

        try:
            response = await httpx_client.post(
                "https://challenge.trio.dev/api/v1/notification",
                json={"status": order.status.value},
            )
            response.raise_for_status()

            print(f"Notification Response:")
            print(f"  Status Code: {response.status_code}")
            print(f"  Headers: {dict(response.headers)}")
            print(f"  Body: {response.text}")
        except Exception:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Failed to send notification",
            )

        order.status = order_update.status

        session.add(order)
        await session.commit()
        await session.refresh(order)

        return order
