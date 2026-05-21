"""Variation models for product customization options.

Defines database models and schemas for product variations
(sizes, flavors, toppings, etc.).
"""

from uuid import UUID, uuid4
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel
from app.models.product_variation_link import ProductVariationLink


class VariationBase(BaseSQLModel):
    """Base variation model with common variation fields.
    
    Attributes:
        name: Variation name (e.g., 'Large', 'Vanilla', 'Extra Shot').
        price_change: Price adjustment for this variation (can be negative).
    """
    name: str
    price_change: float


class Variation(VariationBase, table=True):
    """Variation database model.
    
    Represents a customization option that can be applied to products.
    
    Attributes:
        id: Unique variation identifier (UUID).
        products: Products that offer this variation.
        order_items: Order items that use this variation.
        created_at: Timestamp when variation was created.
        updated_at: Timestamp when variation was last updated.
    """
    id: UUID | None = Field(default_factory=uuid4, primary_key=True, unique=True)

    products: list["Product"] = Relationship(
        back_populates="variations",
        link_model=ProductVariationLink,
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    order_items: list["OrderItem"] = Relationship(
        back_populates="variation", sa_relationship_kwargs={"lazy": "selectin"}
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


class VariationRead(VariationBase):
    """Schema for reading variation data (API responses).
    
    Attributes:
        id: Variation unique identifier.
    """
    id: UUID


from app.models.product import Product
from app.models.order_item import OrderItem

VariationBase.model_rebuild()
Variation.model_rebuild()
VariationRead.model_rebuild()
