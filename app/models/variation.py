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
    """Base variation model with common variation fields."""

    name: str = Field(
        description="Variation name, for example Large, Vanilla, or Extra Shot."
    )
    price_change: float = Field(
        description="Price adjustment for this variation, which may be negative."
    )


class Variation(VariationBase, table=True):
    """Variation database model.

    Represents a customization option that can be applied to products.
    """

    id: UUID | None = Field(
        default_factory=uuid4,
        primary_key=True,
        unique=True,
        description="Unique variation identifier.",
    )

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
        description="Timestamp when the variation was created.",
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        description="Timestamp when the variation was last updated.",
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=datetime.now,
            nullable=True,
        ),
    )


class VariationRead(VariationBase):
    """Schema for reading variation data (API responses)."""

    id: UUID = Field(description="Unique variation identifier.")

    @classmethod
    def openapi_example(cls) -> dict[str, str | float]:
        return {
            "id": "22222222-2222-2222-2222-222222222222",
            "name": "Large",
            "priceChange": 1.25,
        }


from app.models.product import Product
from app.models.order_item import OrderItem

VariationBase.model_rebuild()
Variation.model_rebuild()
VariationRead.model_rebuild()
