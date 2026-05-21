from uuid import UUID, uuid4
from typing import Optional
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel
from app.models.status import StatusEnum


class OrderBase(BaseSQLModel):
    total_price: float
    status: StatusEnum = StatusEnum.WAITING


class Order(OrderBase, table=True):
    id: UUID | None = Field(default_factory=uuid4, primary_key=True, unique=True)

    user_id: UUID | None = Field(default=None, foreign_key="user.id")
    user: Optional["User"] = Relationship(
        back_populates="orders", sa_relationship_kwargs={"lazy": "selectin"}
    )

    items: list["OrderItem"] = Relationship(
        back_populates="order", sa_relationship_kwargs={"lazy": "selectin"}
    )

    created_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
            nullable=True,
        ),
    )


class OrderIn(BaseSQLModel):
    items: list["OrderItemIn"]


class OrderUpdate(BaseSQLModel):
    status: StatusEnum


class OrderRead(OrderBase):
    id: UUID

    items: list["OrderItemRead"]

    created_at: datetime


from app.models.user import User
from app.models.order_item import OrderItem, OrderItemIn, OrderItemRead

Order.model_rebuild()
OrderBase.model_rebuild()
OrderRead.model_rebuild()
