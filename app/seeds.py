import os
import sys
import asyncio

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

from sqlmodel.ext.asyncio.session import AsyncSession

from app.db import engine
from app.models.user import RoleEnum

from tests.factories.user import UserFactory
from tests.factories.product import ProductFactory
from tests.factories.variation import VariationFactory


async def seed():
    async with AsyncSession(engine) as session:
        # Create user
        await UserFactory(
            email="test@test.com", password="test123", role=RoleEnum.MANAGER
        ).create(session=session)

        # Create Latte and its variations
        latte = await ProductFactory(name="Latte", base_price=4.00).create(
            session=session
        )
        pumpkin_spice = await VariationFactory(
            name="Pumpkin Spice", price_change=0.50
        ).create(session=session)
        vanilla = await VariationFactory(name="Vanilla", price_change=0.30).create(
            session=session
        )
        hazelnut = await VariationFactory(name="Hazelnut", price_change=0.40).create(
            session=session
        )
        latte.variations.extend([pumpkin_spice, vanilla, hazelnut])

        # Create Espresso and its variations
        espresso = await ProductFactory(name="Espresso", base_price=2.50).create(
            session=session
        )
        single_shot = await VariationFactory(
            name="Single Shot", price_change=0.00
        ).create(session=session)
        double_shot = await VariationFactory(
            name="Double Shot", price_change=1.00
        ).create(session=session)
        espresso.variations.extend([single_shot, double_shot])

        # Create Macchiato and its variations
        macchiato = await ProductFactory(name="Macchiato", base_price=4.00).create(
            session=session
        )
        caramel = await VariationFactory(name="Caramel", price_change=0.50).create(
            session=session
        )
        # Reuse vanilla variation for Macchiato
        macchiato.variations.extend([caramel, vanilla])

        # Create Iced Coffee and its variations
        iced_coffee = await ProductFactory(name="Iced Coffee", base_price=3.50).create(
            session=session
        )
        regular = await VariationFactory(name="Regular", price_change=0.00).create(
            session=session
        )
        sweetened = await VariationFactory(name="Sweetened", price_change=0.30).create(
            session=session
        )
        extra_ice = await VariationFactory(name="Extra Ice", price_change=0.20).create(
            session=session
        )
        iced_coffee.variations.extend([regular, sweetened, extra_ice])

        # Create Donuts and its variations
        donuts = await ProductFactory(name="Donuts", base_price=2.00).create(
            session=session
        )
        glazed = await VariationFactory(name="Glazed", price_change=0.00).create(
            session=session
        )
        jelly = await VariationFactory(name="Jelly", price_change=0.30).create(
            session=session
        )
        boston_cream = await VariationFactory(
            name="Boston Cream", price_change=0.50
        ).create(session=session)
        donuts.variations.extend([glazed, jelly, boston_cream])

        # Commit all the product-variation links
        await session.commit()


asyncio.run(seed())
