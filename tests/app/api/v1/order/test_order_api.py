import pytest

from unittest.mock import AsyncMock, Mock

from httpx import AsyncClient

from sqlmodel.ext.asyncio.session import AsyncSession

from app.api.v1 import app
from app.models.order import OrderRead
from app.models.status import StatusEnum
from app.models.user import RoleEnum
from app.utils.create_access_token import create_access_token

from tests.factories.order import OrderFactory
from tests.factories.order_item import OrderItemFactory
from tests.factories.product import ProductFactory
from tests.factories.user import UserFactory
from tests.factories.variation import VariationFactory


async def link_product_variation(session: AsyncSession, product, variation) -> None:
    product.variations.append(variation)
    session.add(product)
    await session.commit()
    await session.refresh(product)


@pytest.fixture
def mock_httpx_client():
    httpx_client = AsyncMock()
    app.state.httpx_client = httpx_client

    yield httpx_client

    delattr(app.state, "httpx_client")


@pytest.mark.asyncio
async def test_create_order_api(
    client: AsyncClient, session: AsyncSession, mock_httpx_client: AsyncMock
):
    user = await UserFactory().create(session)
    product = await ProductFactory(base_price=6.0).create(session)
    variation = await VariationFactory(price_change=1.5).create(session)
    await link_product_variation(session, product, variation)
    access_token = create_access_token(user)

    mock_httpx_client.post.return_value = Mock(status_code=200, text="ok")

    response = await client.post(
        "/orders",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "items": [
                {
                    "productId": str(product.id),
                    "variationId": str(variation.id),
                }
            ]
        },
    )

    assert response.status_code == 201
    assert OrderRead.model_validate(response.json())
    assert response.json()["totalPrice"] == 7.5
    assert len(response.json()["items"]) == 1

    mock_httpx_client.post.assert_awaited_once_with(
        "https://challenge.trio.dev/api/v1/payment", json={"value": 7.5}
    )


@pytest.mark.asyncio
async def test_create_order_api_when_variation_not_available_for_product(
    client: AsyncClient, session: AsyncSession, mock_httpx_client: AsyncMock
):
    user = await UserFactory().create(session)
    product = await ProductFactory().create(session)
    variation = await VariationFactory().create(session)
    access_token = create_access_token(user)

    response = await client.post(
        "/orders",
        headers={"Authorization": f"Bearer {access_token}"},
        json={
            "items": [
                {
                    "productId": str(product.id),
                    "variationId": str(variation.id),
                }
            ]
        },
    )

    assert response.status_code == 404
    assert response.json() == {
        "detail": (
            f"Variation with id {variation.id} is not available for product with id {product.id}"
        )
    }
    mock_httpx_client.post.assert_not_awaited()


@pytest.mark.asyncio
async def test_get_order_api(client: AsyncClient, session: AsyncSession):
    user = await UserFactory().create(session)
    product = await ProductFactory().create(session)
    variation = await VariationFactory().create(session)
    order = await OrderFactory(user_id=user.id).create(session)
    await OrderItemFactory(
        order_id=order.id,
        product_id=product.id,
        variation_id=variation.id,
        price=order.total_price,
    ).create(session)
    access_token = create_access_token(user)

    response = await client.get(
        f"/orders/{order.id}", headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 200
    assert OrderRead.model_validate(response.json())
    assert response.json()["id"] == str(order.id)


@pytest.mark.asyncio
async def test_get_order_api_from_another_user(
    client: AsyncClient, session: AsyncSession
):
    owner = await UserFactory().create(session)
    viewer = await UserFactory().create(session)
    order = await OrderFactory(user_id=owner.id).create(session)
    access_token = create_access_token(viewer)

    response = await client.get(
        f"/orders/{order.id}", headers={"Authorization": f"Bearer {access_token}"}
    )

    assert response.status_code == 404
    assert response.json() == {"detail": f"Order with id {order.id} not found"}


@pytest.mark.asyncio
async def test_update_order_status_api(
    client: AsyncClient, session: AsyncSession, mock_httpx_client: AsyncMock
):
    manager = await UserFactory(role=RoleEnum.MANAGER).create(session)
    product = await ProductFactory().create(session)
    variation = await VariationFactory().create(session)
    order = await OrderFactory(user_id=manager.id, status=StatusEnum.WAITING).create(
        session
    )
    await OrderItemFactory(
        order_id=order.id,
        product_id=product.id,
        variation_id=variation.id,
        price=order.total_price,
    ).create(session)
    access_token = create_access_token(manager)

    notification_response = Mock(status_code=200, headers={}, text="ok")
    notification_response.raise_for_status = Mock()
    mock_httpx_client.post.return_value = notification_response

    response = await client.patch(
        f"/orders/{order.id}/status",
        headers={"Authorization": f"Bearer {access_token}"},
        json={"status": StatusEnum.PREPARATION.value},
    )

    assert response.status_code == 200
    assert response.json()["status"] == StatusEnum.PREPARATION.value


@pytest.mark.asyncio
async def test_update_order_status_api_requires_manager_role(
    client: AsyncClient, session: AsyncSession, mock_httpx_client: AsyncMock
):
    customer = await UserFactory(role=RoleEnum.CUSTOMER).create(session)
    order = await OrderFactory(user_id=customer.id, status=StatusEnum.WAITING).create(
        session
    )
    access_token = create_access_token(customer)

    response = await client.patch(
        f"/orders/{order.id}/status",
        headers={"Authorization": f"Bearer {access_token}"},
        json={"status": StatusEnum.PREPARATION.value},
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Manager access required"}
    mock_httpx_client.post.assert_not_awaited()
