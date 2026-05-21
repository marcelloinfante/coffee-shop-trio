from uuid import UUID, uuid4
from typing import Optional
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel


class OrderItemBase(BaseSQLModel):
    price: float


class OrderItem(OrderItemBase, table=True):
    id: UUID | None = Field(default_factory=uuid4, primary_key=True, unique=True)

    order_id: UUID | None = Field(default=None, foreign_key="order.id")
    order: Optional["Order"] = Relationship(
        back_populates="items", sa_relationship_kwargs={"lazy": "selectin"}
    )

    product_id: UUID | None = Field(default=None, foreign_key="product.id")
    product: Optional["Product"] = Relationship(
        back_populates="order_items", sa_relationship_kwargs={"lazy": "selectin"}
    )

    variation_id: UUID | None = Field(default=None, foreign_key="variation.id")
    variation: Optional["Variation"] = Relationship(
        back_populates="order_items", sa_relationship_kwargs={"lazy": "selectin"}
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


class OrderItemIn(BaseSQLModel):
    product_id: UUID
    variation_id: UUID


class OrderItemRead(OrderItemBase):
    product: "ProductRead"
    variation: "VariationRead"


from app.models.order import Order
from app.models.product import Product, ProductRead
from app.models.variation import Variation, VariationRead

OrderItem.model_rebuild()
OrderItemBase.model_rebuild()
OrderItemRead.model_rebuild()
