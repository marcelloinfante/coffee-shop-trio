import pytest

from httpx import AsyncClient
from sqlmodel.ext.asyncio.session import AsyncSession

from tests.factories.product import ProductFactory
from tests.factories.variation import VariationFactory


@pytest.mark.asyncio
async def test_view_menu_returns_products_with_variations(
    client: AsyncClient, session: AsyncSession
):
    latte = await ProductFactory(name="Latte", base_price=4.5).create(session)
    vanilla = await VariationFactory(name="Vanilla", price_change=0.5).create(session)
    large = await VariationFactory(name="Large", price_change=1.25).create(session)

    latte.variations.extend([vanilla, large])
    session.add(latte)
    await session.commit()

    response = await client.get("/menu")

    assert response.status_code == 200

    payload = response.json()

    assert len(payload) == 1
    assert payload[0]["id"] == str(latte.id)
    assert payload[0]["name"] == latte.name
    assert payload[0]["basePrice"] == latte.base_price
    assert {variation["id"] for variation in payload[0]["variations"]} == {
        str(vanilla.id),
        str(large.id),
    }
    assert {variation["name"] for variation in payload[0]["variations"]} == {
        vanilla.name,
        large.name,
    }


@pytest.mark.asyncio
async def test_view_menu_returns_empty_list_when_no_products(client: AsyncClient):
    response = await client.get("/menu")

    assert response.status_code == 200
    assert response.json() == []
