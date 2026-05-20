from sqlmodel import Field
from app.models.base import BaseSQLModel


class ProductVariationLink(BaseSQLModel, table=True):
    product_id: int | None = Field(
        default=None, foreign_key="product.id", primary_key=True
    )
    variation_id: int | None = Field(
        default=None, foreign_key="variation.id", primary_key=True
    )
