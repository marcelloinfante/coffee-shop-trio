from uuid import UUID
from pydantic import Field
from sqlmodel.ext.asyncio.session import AsyncSession

from faker import Faker

from app.models.order import Order
from app.models.status import StatusEnum

from tests.factories.base import BaseFactory

fake = Faker()


class OrderFactory(BaseFactory):
    total_price: float | None = Field(
        default_factory=lambda: round(
            fake.pyfloat(min_value=5.0, max_value=100.0, right_digits=2), 2
        )
    )
    status: StatusEnum | None = StatusEnum.WAITING
    user_id: UUID | None = None

    def new(self) -> Order:
        order_data = self.model_dump()
        return Order.model_validate(order_data)

    async def create(self, session: AsyncSession) -> Order:
        order = self.new()

        session.add(order)
        await session.commit()
        await session.refresh(order)

        return order
