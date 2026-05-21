"""Order models for managing customer orders.

Defines database models and schemas for orders and their lifecycle.
"""

from uuid import UUID, uuid4
from typing import Optional
from datetime import datetime

from sqlmodel import Column, Field, Relationship
from sqlalchemy import DateTime, func

from app.models.base import BaseSQLModel
from app.models.status import StatusEnum


class OrderBase(BaseSQLModel):
    """Base order model with common order fields."""

    total_price: float = Field(description="Total price of the order.")
    status: StatusEnum = Field(
        default=StatusEnum.WAITING,
        description="Current order status.",
    )


class Order(OrderBase, table=True):
    """Order database model.

    Represents a customer order with items, user relationship, and status tracking.
    """

    id: UUID | None = Field(
        default_factory=uuid4,
        primary_key=True,
        unique=True,
        description="Unique order identifier.",
    )

    user_id: UUID | None = Field(
        default=None,
        foreign_key="user.id",
        description="ID of the user who placed the order.",
    )
    user: Optional["User"] = Relationship(
        back_populates="orders", sa_relationship_kwargs={"lazy": "selectin"}
    )

    items: list["OrderItem"] = Relationship(
        back_populates="order", sa_relationship_kwargs={"lazy": "selectin"}
    )

    created_at: datetime | None = Field(
        default=None,
        description="Timestamp when the order was created.",
        sa_column=Column(
            DateTime(timezone=True), server_default=func.now(), nullable=True
        ),
    )

    updated_at: datetime | None = Field(
        default=None,
        description="Timestamp when the order was last updated.",
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=datetime.now,
            nullable=True,
        ),
    )


class OrderIn(BaseSQLModel):
    """Schema for creating a new order."""

    items: list["OrderItemIn"] = Field(
        description="List of order items to include in the order."
    )

    @classmethod
    def openapi_example(cls) -> dict[str, object]:
        return {"items": [OrderItemIn.openapi_example()]}


class OrderUpdate(BaseSQLModel):
    """Schema for updating order status."""

    status: StatusEnum = Field(description="New order status.")

    @classmethod
    def openapi_example(cls) -> dict[str, str]:
        return {"status": StatusEnum.PREPARATION.value}


class OrderRead(OrderBase):
    """Schema for reading order data (API responses)."""

    id: UUID = Field(description="Unique order identifier.")

    items: list["OrderItemRead"] = Field(description="List of items in the order.")

    created_at: datetime = Field(description="Timestamp when the order was created.")

    @classmethod
    def openapi_example(cls) -> dict[str, object]:
        return {
            "id": "33333333-3333-3333-3333-333333333333",
            "totalPrice": 5.75,
            "status": StatusEnum.WAITING.value,
            "items": [OrderItemRead.openapi_example()],
            "createdAt": "2026-05-21T10:15:00Z",
        }


from app.models.user import User
from app.models.order_item import OrderItem, OrderItemIn, OrderItemRead

Order.model_rebuild()
OrderBase.model_rebuild()
OrderRead.model_rebuild()
