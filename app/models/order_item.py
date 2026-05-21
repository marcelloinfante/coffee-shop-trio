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
    """Base order item model with common order item fields.
    
    Attributes:
        price: Price of this specific item (product base price + variation).
    """
    price: float


class OrderItem(OrderItemBase, table=True):
    """Order item database model.
    
    Represents a single item in an order with its product, variation, and price.
    
    Attributes:
        id: Unique order item identifier (UUID).
        order_id: ID of the order this item belongs to.
        order: The order this item belongs to.
        product_id: ID of the product.
        product: The product being ordered.
        variation_id: ID of the variation selected.
        variation: The variation selected for this product.
        created_at: Timestamp when order item was created.
        updated_at: Timestamp when order item was last updated.
    """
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
    """Schema for creating a new order item.
    
    Attributes:
        product_id: ID of the product to order.
        variation_id: ID of the variation to apply.
    """
    product_id: UUID
    variation_id: UUID


class OrderItemRead(OrderItemBase):
    """Schema for reading order item data (API responses).
    
    Attributes:
        product: Product information.
        variation: Variation information.
    """
    product: "ProductRead"
    variation: "VariationRead"


from app.models.order import Order
from app.models.product import Product, ProductRead
from app.models.variation import Variation, VariationRead

OrderItem.model_rebuild()
OrderItemBase.model_rebuild()
OrderItemRead.model_rebuild()
