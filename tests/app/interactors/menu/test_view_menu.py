import pytest

from sqlmodel.ext.asyncio.session import AsyncSession

from app.interactors.menu.view_menu import ViewMenu

from tests.factories.product import ProductFactory
from tests.factories.variation import VariationFactory


@pytest.mark.asyncio
async def test_view_menu_returns_products_with_variations(session: AsyncSession):
    espresso = await ProductFactory(name="Espresso", base_price=3.5).create(session)
    latte = await ProductFactory(name="Latte", base_price=4.5).create(session)
    extra_shot = await VariationFactory(name="Extra Shot", price_change=1.0).create(
        session
    )
    oat_milk = await VariationFactory(name="Oat Milk", price_change=0.75).create(
        session
    )

    latte.variations.extend([extra_shot, oat_milk])
    session.add(latte)
    await session.commit()

    result = await ViewMenu.call(session)

    assert len(result) == 2

    products_by_name = {product.name: product for product in result}

    assert products_by_name["Espresso"].base_price == espresso.base_price
    assert products_by_name["Espresso"].variations == []
    assert {variation.name for variation in products_by_name["Latte"].variations} == {
        "Extra Shot",
        "Oat Milk",
    }
    assert {
        variation.price_change for variation in products_by_name["Latte"].variations
    } == {
        extra_shot.price_change,
        oat_milk.price_change,
    }
