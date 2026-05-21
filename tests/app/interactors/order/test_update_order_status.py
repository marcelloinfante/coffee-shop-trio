from uuid import uuid4

import pytest

from unittest.mock import AsyncMock, Mock

from fastapi import HTTPException

from sqlmodel.ext.asyncio.session import AsyncSession

from app.interactors.order.update_order_status import UpdateOrderStatus
from app.models.order import Order, OrderUpdate
from app.models.status import StatusEnum
from app.models.user import RoleEnum

from tests.factories.order import OrderFactory
from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_update_order_status(session: AsyncSession):
    manager = await UserFactory(role=RoleEnum.MANAGER).create(session)
    order = await OrderFactory(user_id=manager.id, status=StatusEnum.WAITING).create(
        session
    )
    httpx_client = AsyncMock()
    notification_response = Mock(status_code=200, headers={}, text="ok")
    notification_response.raise_for_status = Mock()
    httpx_client.post.return_value = notification_response

    result = await UpdateOrderStatus.call(
        order.id,
        OrderUpdate(status=StatusEnum.PREPARATION),
        session,
        manager,
        httpx_client,
    )

    assert isinstance(result, Order)
    assert result.status == StatusEnum.PREPARATION

    httpx_client.post.assert_awaited_once_with(
        "https://challenge.trio.dev/api/v1/notification",
        json={"status": StatusEnum.WAITING.value},
    )


@pytest.mark.asyncio
async def test_update_order_status_with_invalid_transition(session: AsyncSession):
    manager = await UserFactory(role=RoleEnum.MANAGER).create(session)
    order = await OrderFactory(user_id=manager.id, status=StatusEnum.WAITING).create(
        session
    )
    httpx_client = AsyncMock()

    with pytest.raises(HTTPException) as exc_info:
        await UpdateOrderStatus.call(
            order.id,
            OrderUpdate(status=StatusEnum.READY),
            session,
            manager,
            httpx_client,
        )

    assert exc_info.value.status_code == 400
    assert exc_info.value.detail == "Invalid status transition from Waiting to Ready"
    httpx_client.post.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_order_status_when_order_is_missing(session: AsyncSession):
    manager = await UserFactory(role=RoleEnum.MANAGER).create(session)
    missing_order_id = uuid4()
    httpx_client = AsyncMock()

    with pytest.raises(HTTPException) as exc_info:
        await UpdateOrderStatus.call(
            missing_order_id,
            OrderUpdate(status=StatusEnum.PREPARATION),
            session,
            manager,
            httpx_client,
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == f"Order with id {missing_order_id} not found"
    httpx_client.post.assert_not_awaited()


@pytest.mark.asyncio
async def test_update_order_status_when_notification_fails(session: AsyncSession):
    manager = await UserFactory(role=RoleEnum.MANAGER).create(session)
    order = await OrderFactory(user_id=manager.id, status=StatusEnum.WAITING).create(
        session
    )
    httpx_client = AsyncMock()
    notification_response = Mock()
    notification_response.raise_for_status.side_effect = Exception("boom")
    httpx_client.post.return_value = notification_response

    with pytest.raises(HTTPException) as exc_info:
        await UpdateOrderStatus.call(
            order.id,
            OrderUpdate(status=StatusEnum.PREPARATION),
            session,
            manager,
            httpx_client,
        )

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail == "Failed to send notification"
