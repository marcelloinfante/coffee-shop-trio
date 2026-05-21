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
    """Base product model with common product fields.

    Attributes:
        name: Product name (e.g., 'Latte', 'Espresso').
        base_price: Base price before variations.
    """

    name: str
    base_price: float


class Product(ProductBase, table=True):
    """Product database model.

    Represents a menu item that can be ordered with different variations.

    Attributes:
        id: Unique product identifier (UUID).
        variations: Available variations for this product (sizes, flavors, etc.).
        order_items: Order items that include this product.
        created_at: Timestamp when product was created.
        updated_at: Timestamp when product was last updated.
    """

    id: UUID | None = Field(default_factory=uuid4, primary_key=True, unique=True)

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
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=datetime.now,
            nullable=True,
        ),
    )


class ProductRead(ProductBase):
    """Schema for reading product data (API responses).

    Attributes:
        id: Product unique identifier.
    """

    id: UUID


class ProductMenuRead(ProductRead):
    """Schema for reading menu product data with available variations."""

    variations: list["VariationRead"] = []


from app.models.variation import Variation, VariationRead
from app.models.order_item import OrderItem

Product.model_rebuild()
ProductBase.model_rebuild()
ProductRead.model_rebuild()
ProductMenuRead.model_rebuild()
