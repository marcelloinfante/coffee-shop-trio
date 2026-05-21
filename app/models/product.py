"""Product models for menu items.

Defines database models and schemas for products in the coffee shop menu.
"""

from uuid import UUID, uuid4
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel
from app.models.product_variation_link import ProductVariationLink


class ProductBase(BaseSQLModel):
    """Base product model with common product fields."""

    name: str = Field(description="Product name, for example Latte or Espresso.")
    base_price: float = Field(description="Base price before variations.")


class Product(ProductBase, table=True):
    """Product database model.

    Represents a menu item that can be ordered with different variations.
    """

    id: UUID | None = Field(
        default_factory=uuid4,
        primary_key=True,
        unique=True,
        description="Unique product identifier.",
    )

    variations: list["Variation"] = Relationship(
        back_populates="products",
        link_model=ProductVariationLink,
        sa_relationship_kwargs={"lazy": "selectin"},
    )

    order_items: list["OrderItem"] = Relationship(
        back_populates="product", sa_relationship_kwargs={"lazy": "selectin"}
    )

    created_at: datetime | None = Field(
        default=None,
        description="Timestamp when the product was created.",
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        description="Timestamp when the product was last updated.",
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=datetime.now,
            nullable=True,
        ),
    )


class ProductRead(ProductBase):
    """Schema for reading product data (API responses)."""

    id: UUID = Field(description="Unique product identifier.")

    @classmethod
    def openapi_example(cls) -> dict[str, str | float]:
        return {
            "id": "11111111-1111-1111-1111-111111111111",
            "name": "Latte",
            "basePrice": 4.5,
        }


class ProductMenuRead(ProductRead):
    """Schema for reading menu product data with available variations."""

    variations: list["VariationRead"] = Field(
        default=[],
        description="Available variations for this product.",
    )

    @classmethod
    def openapi_example(cls) -> dict[str, object]:
        return {
            **ProductRead.openapi_example(),
            "variations": [VariationRead.openapi_example()],
        }


from app.models.variation import Variation, VariationRead
from app.models.order_item import OrderItem

Product.model_rebuild()
ProductBase.model_rebuild()
ProductRead.model_rebuild()
ProductMenuRead.model_rebuild()
