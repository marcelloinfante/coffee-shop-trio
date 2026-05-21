from uuid import UUID, uuid4
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel
from app.models.product_variation_link import ProductVariationLink


class VariationBase(BaseSQLModel):
    name: str
    price_change: float


class Variation(VariationBase, table=True):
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
    id: UUID


from app.models.product import Product
from app.models.order_item import OrderItem

VariationBase.model_rebuild()
Variation.model_rebuild()
VariationRead.model_rebuild()
