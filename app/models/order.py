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
    """Base order model with common order fields.
    
    Attributes:
        total_price: Total price of the order.
        status: Current order status (WAITING, PREPARATION, READY, DELIVERED).
    """
    total_price: float
    status: StatusEnum = StatusEnum.WAITING


class Order(OrderBase, table=True):
    """Order database model.
    
    Represents a customer order with items, user relationship, and status tracking.
    
    Attributes:
        id: Unique order identifier (UUID).
        user_id: ID of the user who placed the order.
        user: User who placed the order.
        items: List of order items (products with variations).
        created_at: Timestamp when order was created.
        updated_at: Timestamp when order was last updated.
    """
    id: UUID | None = Field(default_factory=uuid4, primary_key=True, unique=True)

    user_id: UUID | None = Field(default=None, foreign_key="user.id")
    user: Optional["User"] = Relationship(
        back_populates="orders", sa_relationship_kwargs={"lazy": "selectin"}
    )

    items: list["OrderItem"] = Relationship(
        back_populates="order", sa_relationship_kwargs={"lazy": "selectin"}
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


class OrderIn(BaseSQLModel):
    """Schema for creating a new order.
    
    Attributes:
        items: List of order items to include in the order.
    """
    items: list["OrderItemIn"]


class OrderUpdate(BaseSQLModel):
    """Schema for updating order status.
    
    Attributes:
        status: New order status.
    """
    status: StatusEnum


class OrderRead(OrderBase):
    """Schema for reading order data (API responses).
    
    Attributes:
        id: Order unique identifier.
        items: List of items in the order.
        created_at: Order creation timestamp.
    """
    id: UUID

    items: list["OrderItemRead"]

    created_at: datetime


from app.models.user import User
from app.models.order_item import OrderItem, OrderItemIn, OrderItemRead

Order.model_rebuild()
OrderBase.model_rebuild()
OrderRead.model_rebuild()
