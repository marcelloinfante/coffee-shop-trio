from uuid import UUID

from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.models.order import Order

from app.decorators.handle_http_exception import handle_http_exception


class GetOrder:
    @classmethod
    @handle_http_exception
    async def call(
        cls, order_id: UUID, session: AsyncSession, current_user: User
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

        return order
