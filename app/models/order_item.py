"""Order item models for individual items within orders.

Defines database models and schemas for order items, which represent
specific product-variation combinations in an order.
"""

from uuid import UUID, uuid4
from typing import Optional
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel


class OrderItemBase(BaseSQLModel):
    """Base order item model with common order item fields."""

    price: float = Field(
        description="Price of this specific item (product base price plus variation)."
    )


class OrderItem(OrderItemBase, table=True):
    """Order item database model.

    Represents a single item in an order with its product, variation, and price.
    """

    id: UUID | None = Field(
        default_factory=uuid4,
        primary_key=True,
        unique=True,
        description="Unique order item identifier.",
    )

    order_id: UUID | None = Field(
        default=None,
        foreign_key="order.id",
        description="ID of the order this item belongs to.",
    )
    order: Optional["Order"] = Relationship(
        back_populates="items", sa_relationship_kwargs={"lazy": "selectin"}
    )

    product_id: UUID | None = Field(
        default=None,
        foreign_key="product.id",
        description="ID of the product being ordered.",
    )
    product: Optional["Product"] = Relationship(
        back_populates="order_items", sa_relationship_kwargs={"lazy": "selectin"}
    )

    variation_id: UUID | None = Field(
        default=None,
        foreign_key="variation.id",
        description="ID of the selected variation.",
    )
    variation: Optional["Variation"] = Relationship(
        back_populates="order_items", sa_relationship_kwargs={"lazy": "selectin"}
    )

    created_at: datetime | None = Field(
        default=None,
        description="Timestamp when the order item was created.",
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        description="Timestamp when the order item was last updated.",
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=datetime.now,
            nullable=True,
        ),
    )


class OrderItemIn(BaseSQLModel):
    """Schema for creating a new order item."""

    product_id: UUID = Field(description="ID of the product to order.")
    variation_id: UUID = Field(description="ID of the variation to apply.")

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {
            "productId": "11111111-1111-1111-1111-111111111111",
            "variationId": "22222222-2222-2222-2222-222222222222",
        }


class OrderItemRead(OrderItemBase):
    """Schema for reading order item data (API responses)."""

    product: "ProductRead" = Field(description="Product information.")
    variation: "VariationRead" = Field(description="Variation information.")

    @classmethod
    def openapi_example(cls) -> dict[str, object]:
        return {
            "price": 5.75,
            "product": ProductRead.openapi_example(),
            "variation": VariationRead.openapi_example(),
        }


from app.models.order import Order
from app.models.product import Product, ProductRead
from app.models.variation import Variation, VariationRead

OrderItem.model_rebuild()
OrderItemBase.model_rebuild()
OrderItemRead.model_rebuild()
