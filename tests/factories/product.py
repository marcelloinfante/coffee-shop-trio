from pydantic import Field
from sqlmodel.ext.asyncio.session import AsyncSession

from faker import Faker

from app.models.product import Product

from tests.factories.base import BaseFactory

fake = Faker()


class ProductFactory(BaseFactory):
    name: str | None = Field(default_factory=lambda: fake.unique.word().capitalize())
    base_price: float | None = Field(
        default_factory=lambda: round(
            fake.pyfloat(min_value=1.0, max_value=50.0, right_digits=2), 2
        )
    )

    def new(self) -> Product:
        product_data = self.model_dump()
        return Product.model_validate(product_data)

    async def create(self, session: AsyncSession) -> Product:
        product = self.new()

        session.add(product)
        await session.commit()
        await session.refresh(product)

        return product
