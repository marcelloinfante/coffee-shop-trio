"""Order management API endpoints.

Provides routes for creating orders, viewing order details,
and updating order status (manager only).
"""

from uuid import UUID
from typing import Annotated

from fastapi import APIRouter, Body, Depends, Path, Request

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User, RoleEnum
from app.models.order import OrderIn, OrderRead, OrderUpdate
from app.models.base import ErrorResponse, ValidationErrorResponse

from app.dependencies.get_session import get_session
from app.dependencies.get_current_user import GetCurrentUser

from app.interactors.order.get_order import GetOrder
from app.interactors.order.create_order import CreateOrder
from app.interactors.order.update_order_status import UpdateOrderStatus

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post(
    "",
    response_model=OrderRead,
    status_code=201,
    summary="Create a new order",
    description="Validate the selected products and variations, process payment, and persist a new customer order.",
    response_description="Created order",
    responses={
        201: OrderRead.openapi_response("Created order"),
        402: ErrorResponse.openapi_response_with_detail(
            "Payment was declined",
            "Payment failed: {'error': 'declined'}",
        ),
        404: ErrorResponse.openapi_response_with_detail(
            "Referenced product or variation was not found",
            "Product with id 11111111-1111-1111-1111-111111111111 not found",
        ),
        422: ValidationErrorResponse.openapi_response("Invalid order payload"),
        503: ErrorResponse.openapi_response_with_detail(
            "Payment service unavailable",
            "Payment service unavailable: All connection attempts failed",
        ),
    },
)
async def create_order(
    order: Annotated[
        OrderIn,
        Body(
            openapi_examples=OrderIn.openapi_examples(
                summary="Single-item order request"
            )
        ),
    ],
    request: Request,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser()),
):
    """Place a new order"""
    return await CreateOrder.call(
        order, session, current_user, request.app.state.httpx_client
    )


@router.get(
    "/{order_id}",
    response_model=OrderRead,
    status_code=200,
    summary="Get one order",
    description="Return the details for a single order that belongs to the authenticated user.",
    response_description="Order details",
    responses={
        200: OrderRead.openapi_response("Order details"),
        404: ErrorResponse.openapi_response_with_detail(
            "Order was not found",
            "Order with id 33333333-3333-3333-3333-333333333333 not found",
        ),
    },
)
async def get_order(
    order_id: Annotated[
        UUID,
        Path(description="Unique identifier of the order to fetch."),
    ],
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser()),
):
    """View order details"""
    return await GetOrder.call(order_id, session, current_user)


@router.patch(
    "/{order_id}/status",
    response_model=OrderRead,
    status_code=200,
    summary="Update an order status",
    description="Advance an order to its next allowed status. This endpoint is restricted to managers.",
    response_description="Updated order",
    responses={
        200: OrderRead.openapi_response(
            "Updated order",
            example={
                **OrderRead.openapi_example(),
                "status": "Preparation",
            },
        ),
        400: ErrorResponse.openapi_response_with_detail(
            "Invalid status transition",
            "Invalid status transition from Waiting to Delivered",
        ),
        404: ErrorResponse.openapi_response_with_detail(
            "Order was not found",
            "Order with id 33333333-3333-3333-3333-333333333333 not found",
        ),
        422: ValidationErrorResponse.openapi_response("Invalid order status payload"),
        503: ErrorResponse.openapi_response_with_detail(
            "Notification delivery failed",
            "Failed to send notification",
        ),
    },
)
async def update_order_status(
    order_id: Annotated[
        UUID,
        Path(description="Unique identifier of the order to update."),
    ],
    request: Request,
    order_update: Annotated[
        OrderUpdate,
        Body(
            openapi_examples=OrderUpdate.openapi_examples(
                summary="Advance the order to the next status"
            )
        ),
    ],
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(GetCurrentUser(role=RoleEnum.MANAGER)),
):
    """Update order status"""
    return await UpdateOrderStatus.call(
        order_id, order_update, session, current_user, request.app.state.httpx_client
    )
