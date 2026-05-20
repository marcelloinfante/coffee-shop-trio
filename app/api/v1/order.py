from uuid import UUID
from fastapi import APIRouter, Depends

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.models.order import OrderIn, OrderRead, OrderUpdate

from app.dependencies.get_session import get_session
from app.dependencies.get_current_user import get_current_user

from app.interactors.order.create_order import CreateOrder
from app.interactors.order.get_order import GetOrder
from app.interactors.order.update_order_status import UpdateOrderStatus

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=201)
async def create_order(
    order: OrderIn,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Place a new order"""
    return await CreateOrder.call(order, session, current_user)


@router.get("/{order_id}", response_model=OrderRead, status_code=200)
async def get_order(
    order_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """View order details"""
    return await GetOrder.call(order_id, session, current_user)


@router.patch("/{order_id}/status", response_model=OrderRead, status_code=200)
async def update_order_status(
    order_id: UUID,
    order_update: OrderUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
):
    """Update order status"""
    return await UpdateOrderStatus.call(order_id, order_update, session, current_user)
