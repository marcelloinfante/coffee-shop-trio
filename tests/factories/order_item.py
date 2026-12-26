from uuid import UUID
from pydantic import Field
from sqlmodel.ext.asyncio.session import AsyncSession

from faker import Faker

from app.models.order_item import OrderItem

from tests.factories.base import BaseFactory

fake = Faker()


class OrderItemFactory(BaseFactory):
    price: float | None = Field(
        default_factory=lambda: round(
            fake.pyfloat(min_value=1.0, max_value=20.0, right_digits=2), 2
        )
    )
    order_id: UUID | None = None
    product_id: UUID | None = None
    variation_id: UUID | None = None

    def new(self) -> OrderItem:
        order_item_data = self.model_dump()
        return OrderItem.model_validate(order_item_data)

    async def create(self, session: AsyncSession) -> OrderItem:
        order_item = self.new()

        session.add(order_item)
        await session.commit()
        await session.refresh(order_item)

        return order_item
