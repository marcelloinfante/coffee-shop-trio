from uuid import UUID, uuid4
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel
from app.models.product_variation_link import ProductVariationLink


class ProductBase(BaseSQLModel):
    name: str
    base_price: float


class Product(ProductBase, table=True):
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
            onupdate=func.now(),
            nullable=True,
        ),
    )


class ProductRead(ProductBase):
    id: UUID


from app.models.variation import Variation
from app.models.order_item import OrderItem

Product.model_rebuild()
ProductBase.model_rebuild()
ProductRead.model_rebuild()
