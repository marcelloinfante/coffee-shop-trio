from pydantic import Field
from sqlmodel.ext.asyncio.session import AsyncSession

from faker import Faker

from app.models.variation import Variation

from tests.factories.base import BaseFactory

fake = Faker()


class VariationFactory(BaseFactory):
    name: str | None = Field(default_factory=lambda: fake.unique.word().capitalize())
    price_change: float | None = Field(
        default_factory=lambda: round(
            fake.pyfloat(min_value=-2.0, max_value=5.0, right_digits=2), 2
        )
    )

    def new(self) -> Variation:
        variation_data = self.model_dump()
        return Variation.model_validate(variation_data)

    async def create(self, session: AsyncSession) -> Variation:
        variation = self.new()

        session.add(variation)
        await session.commit()
        await session.refresh(variation)

        return variation
