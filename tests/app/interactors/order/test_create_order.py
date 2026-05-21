import httpx
import pytest

from unittest.mock import AsyncMock, Mock

from fastapi import HTTPException

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.interactors.order.create_order import CreateOrder
from app.models.order import Order, OrderIn
from app.models.order_item import OrderItem, OrderItemIn

from tests.factories.product import ProductFactory
from tests.factories.user import UserFactory
from tests.factories.variation import VariationFactory


async def link_product_variation(session: AsyncSession, product, variation) -> None:
    product.variations.append(variation)
    session.add(product)
    await session.commit()
    await session.refresh(product)


@pytest.mark.asyncio
async def test_create_order(session: AsyncSession):
    user = await UserFactory().create(session)
    product = await ProductFactory(base_price=7.5).create(session)
    variation = await VariationFactory(price_change=1.25).create(session)
    await link_product_variation(session, product, variation)
    httpx_client = AsyncMock()
    httpx_client.post.return_value = Mock(status_code=200, text="ok")

    result = await CreateOrder.call(
        OrderIn(
            items=[
                OrderItemIn(product_id=product.id, variation_id=variation.id),
            ]
        ),
        session,
        user,
        httpx_client,
    )

    order_items = (
        await session.exec(select(OrderItem).where(OrderItem.order_id == result.id))
    ).all()

    assert isinstance(result, Order)
    assert result.user_id == user.id
    assert result.total_price == 8.75
    assert len(order_items) == 1
    assert order_items[0].price == 8.75

    httpx_client.post.assert_awaited_once_with(
        "https://challenge.trio.dev/api/v1/payment", json={"value": 8.75}
    )


@pytest.mark.asyncio
async def test_create_order_without_product(session: AsyncSession):
    user = await UserFactory().create(session)
    variation = await VariationFactory().create(session)

    with pytest.raises(HTTPException) as exc_info:
        await CreateOrder.call(
            OrderIn(
                items=[
                    OrderItemIn(
                        product_id=user.id,
                        variation_id=variation.id,
                    ),
                ]
            ),
            session,
            user,
            AsyncMock(),
        )

    assert exc_info.value.status_code == 404
    assert f"Product with id {user.id} not found" == exc_info.value.detail


@pytest.mark.asyncio
async def test_create_order_with_variation_not_available_for_product(
    session: AsyncSession,
):
    user = await UserFactory().create(session)
    product = await ProductFactory().create(session)
    variation = await VariationFactory().create(session)
    httpx_client = AsyncMock()

    with pytest.raises(HTTPException) as exc_info:
        await CreateOrder.call(
            OrderIn(
                items=[
                    OrderItemIn(product_id=product.id, variation_id=variation.id),
                ]
            ),
            session,
            user,
            httpx_client,
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == (
        f"Variation with id {variation.id} is not available for product with id {product.id}"
    )
    httpx_client.post.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_order_without_variation(session: AsyncSession):
    user = await UserFactory().create(session)
    product = await ProductFactory().create(session)

    with pytest.raises(HTTPException) as exc_info:
        await CreateOrder.call(
            OrderIn(
                items=[
                    OrderItemIn(
                        product_id=product.id,
                        variation_id=user.id,
                    ),
                ]
            ),
            session,
            user,
            AsyncMock(),
        )

    assert exc_info.value.status_code == 404
    assert exc_info.value.detail == f"Variation with id {user.id} not found"


@pytest.mark.asyncio
async def test_create_order_when_payment_fails(session: AsyncSession):
    user = await UserFactory().create(session)
    product = await ProductFactory(base_price=10.0).create(session)
    variation = await VariationFactory(price_change=2.5).create(session)
    await link_product_variation(session, product, variation)
    httpx_client = AsyncMock()
    httpx_client.post.return_value = Mock(
        status_code=500, json=lambda: {"error": "declined"}
    )

    with pytest.raises(HTTPException) as exc_info:
        await CreateOrder.call(
            OrderIn(
                items=[
                    OrderItemIn(product_id=product.id, variation_id=variation.id),
                ]
            ),
            session,
            user,
            httpx_client,
        )

    assert exc_info.value.status_code == 402
    assert exc_info.value.detail == "Payment failed: {'error': 'declined'}"


@pytest.mark.asyncio
async def test_create_order_when_payment_service_is_unavailable(session: AsyncSession):
    user = await UserFactory().create(session)
    product = await ProductFactory().create(session)
    variation = await VariationFactory().create(session)
    await link_product_variation(session, product, variation)
    httpx_client = AsyncMock()
    httpx_client.post.side_effect = httpx.RequestError("boom")

    with pytest.raises(HTTPException) as exc_info:
        await CreateOrder.call(
            OrderIn(
                items=[
                    OrderItemIn(product_id=product.id, variation_id=variation.id),
                ]
            ),
            session,
            user,
            httpx_client,
        )

    assert exc_info.value.status_code == 503
    assert exc_info.value.detail == "Payment service unavailable: boom"
