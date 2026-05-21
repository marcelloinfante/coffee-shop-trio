"""Product-Variation link model for many-to-many relationships.

Defines the association table linking products with their available variations.
"""

from uuid import UUID
from sqlmodel import Field
from app.models.base import BaseSQLModel


class ProductVariationLink(BaseSQLModel, table=True):
    """Link table for Product-Variation many-to-many relationship.

    Associates products with their available variations.
    """

    product_id: UUID | None = Field(
        default=None,
        foreign_key="product.id",
        primary_key=True,
        description="ID of the product.",
    )
    variation_id: UUID | None = Field(
        default=None,
        foreign_key="variation.id",
        primary_key=True,
        description="ID of the variation.",
    )
