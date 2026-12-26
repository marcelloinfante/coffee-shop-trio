import pytest

from fastapi import HTTPException

from sqlmodel.ext.asyncio.session import AsyncSession

from app.interactors.order.get_order import GetOrder
from app.models.order import Order

from tests.factories.order import OrderFactory
from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_get_order(session: AsyncSession):
    user = await UserFactory().create(session)
    order = await OrderFactory(user_id=user.id).create(session)

    result = await GetOrder.call(order.id, session, user)

    assert isinstance(result, Order)
    assert result.id == order.id
    assert result.user_id == user.id


@pytest.mark.asyncio
async def test_get_order_from_another_user(session: AsyncSession):
    owner = await UserFactory().create(session)
    viewer = await UserFactory().create(session)
    order = await OrderFactory(user_id=owner.id).create(session)

    with pytest.raises(HTTPException) as exc_info:
        await GetOrder.call(order.id, session, viewer)

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == f"Order with id {order.id} not found"
