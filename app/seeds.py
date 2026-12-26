import os
import sys
import asyncio

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.dirname(SCRIPT_DIR))

from sqlmodel.ext.asyncio.session import AsyncSession

from app.db import engine
from app.models.user import User, RoleEnum
from app.models.product import Product
from app.models.variation import Variation
from app.logger import get_logger, setup_logging
from app.utils.encrypt_password import encrypt_password

setup_logging()
logger = get_logger(__name__)


async def seed():
    """Seed the database with initial test data.

    Populates the database with:
    - A test manager user account
    - Coffee products (Latte, Espresso, Macchiato, Iced Coffee)
    - Food items (Donuts)
    - Various product variations (flavors, sizes, toppings)

    This function should be run once during initial setup or testing.
    """
    async with AsyncSession(engine) as session:
        logger.info("Starting database seed")

        # Create user
        user = User(
            email="test@test.com",
            first_name="Test",
            last_name="User",
            hashed_password=encrypt_password("test123"),
            role=RoleEnum.MANAGER,
        )
        session.add(user)
        logger.debug("Created user: %s", user.email)

        # Create Latte and its variations
        latte = Product(name="Latte", base_price=4.00)
        session.add(latte)

        pumpkin_spice = Variation(name="Pumpkin Spice", price_change=0.50)
        session.add(pumpkin_spice)

        vanilla = Variation(name="Vanilla", price_change=0.30)
        session.add(vanilla)

        hazelnut = Variation(name="Hazelnut", price_change=0.40)
        session.add(hazelnut)

        latte.variations.extend([pumpkin_spice, vanilla, hazelnut])
        logger.debug("Created product: %s", latte.name)

        # Create Espresso and its variations
        espresso = Product(name="Espresso", base_price=2.50)
        session.add(espresso)

        single_shot = Variation(name="Single Shot", price_change=0.00)
        session.add(single_shot)

        double_shot = Variation(name="Double Shot", price_change=1.00)
        session.add(double_shot)

        espresso.variations.extend([single_shot, double_shot])
        logger.debug("Created product: %s", espresso.name)

        # Create Macchiato and its variations
        macchiato = Product(name="Macchiato", base_price=4.00)
        session.add(macchiato)

        caramel = Variation(name="Caramel", price_change=0.50)
        session.add(caramel)

        # Reuse vanilla variation for Macchiato
        macchiato.variations.extend([caramel, vanilla])
        logger.debug("Created product: %s", macchiato.name)

        # Create Iced Coffee and its variations
        iced_coffee = Product(name="Iced Coffee", base_price=3.50)
        session.add(iced_coffee)

        regular = Variation(name="Regular", price_change=0.00)
        session.add(regular)

        sweetened = Variation(name="Sweetened", price_change=0.30)
        session.add(sweetened)

        extra_ice = Variation(name="Extra Ice", price_change=0.20)
        session.add(extra_ice)

        iced_coffee.variations.extend([regular, sweetened, extra_ice])
        logger.debug("Created product: %s", iced_coffee.name)

        # Create Donuts and its variations
        donuts = Product(name="Donuts", base_price=2.00)
        session.add(donuts)

        glazed = Variation(name="Glazed", price_change=0.00)
        session.add(glazed)

        jelly = Variation(name="Jelly", price_change=0.30)
        session.add(jelly)

        boston_cream = Variation(name="Boston Cream", price_change=0.50)
        session.add(boston_cream)

        donuts.variations.extend([glazed, jelly, boston_cream])
        logger.debug("Created product: %s", donuts.name)

        # Commit all the product-variation links
        await session.commit()
        logger.info("Database seed completed successfully")


asyncio.run(seed())
