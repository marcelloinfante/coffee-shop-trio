"""Order management API endpoints.

Provides routes for creating orders, viewing order details,
and updating order status (manager only).
"""

from uuid import UUID
from fastapi import APIRouter, Request, Depends

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, RoleEnum
from app.models.order import OrderIn, OrderRead, OrderUpdate

from app.dependencies.get_session import get_session
from app.dependencies.get_current_user import GetCurrentUser

from app.interactors.order.get_order import GetOrder
from app.interactors.order.create_order import CreateOrder
from app.interactors.order.update_order_status import UpdateOrderStatus

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderRead, status_code=201)
async def create_order(
    order: OrderIn,
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser()),
):
    """Place a new order"""
    return await CreateOrder.call(
        order, session, current_user, request.app.state.httpx_client
    )


@router.get("/{order_id}", response_model=OrderRead, status_code=200)
async def get_order(
    order_id: UUID,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser()),
):
    """View order details"""
    return await GetOrder.call(order_id, session, current_user)


@router.patch("/{order_id}/status", response_model=OrderRead, status_code=200)
async def update_order_status(
    order_id: UUID,
    request: Request,
    order_update: OrderUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser(role=RoleEnum.MANAGER)),
):
    """Update order status"""
    return await UpdateOrderStatus.call(
        order_id, order_update, session, current_user, request.app.state.httpx_client
    )
