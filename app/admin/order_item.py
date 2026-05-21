"""Admin panel view for OrderItem model.

Provides CRUD interface for managing order items in the admin panel.
"""

from sqladmin import ModelView

from app.models.order_item import OrderItem


class OrderItemAdmin(ModelView, model=OrderItem):
    """Admin view for managing OrderItem records.
    
    Provides interface for viewing and managing individual items
    within orders in the SQLAdmin admin panel.
    """
    icon = "fa-solid fa-list"

    column_list = [
        OrderItem.id,
        OrderItem.price,
        OrderItem.order,
        OrderItem.product,
        OrderItem.variation,
        OrderItem.created_at,
        OrderItem.updated_at,
    ]

    column_sortable_list = [
        OrderItem.id,
        OrderItem.price,
        OrderItem.created_at,
        OrderItem.updated_at,
    ]

    column_searchable_list = [
        OrderItem.id,
    ]

    column_details_list = [
        OrderItem.id,
        OrderItem.price,
        OrderItem.order,
        OrderItem.product,
        OrderItem.variation,
        OrderItem.created_at,
        OrderItem.updated_at,
    ]

    form_columns = [
        OrderItem.price,
        OrderItem.order,
        OrderItem.product,
        OrderItem.variation,
    ]

    column_formatters = {
        OrderItem.order: lambda m, a: f"Order {m.order.id}" if m.order else None,
        OrderItem.product: lambda m, a: m.product.name if m.product else None,
        OrderItem.variation: lambda m, a: m.variation.name if m.variation else None,
        OrderItem.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        OrderItem.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }

    column_formatters_detail = {
        OrderItem.order: lambda m, a: f"Order {m.order.id}" if m.order else None,
        OrderItem.product: lambda m, a: m.product.name if m.product else None,
        OrderItem.variation: lambda m, a: m.variation.name if m.variation else None,
        OrderItem.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        OrderItem.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }
