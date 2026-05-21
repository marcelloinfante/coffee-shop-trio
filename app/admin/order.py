"""Admin panel view for Order model.

Provides CRUD interface for managing orders in the admin panel.
"""

from sqladmin import ModelView

from app.models.order import Order


class OrderAdmin(ModelView, model=Order):
    """Admin view for managing Order records.
    
    Provides interface for viewing and managing customer orders
    in the SQLAdmin admin panel.
    """
    icon = "fa-solid fa-shopping-cart"

    column_list = [
        Order.id,
        Order.total_price,
        Order.status,
        Order.user_id,
        Order.user,
        Order.items,
        Order.created_at,
        Order.updated_at,
    ]

    column_sortable_list = [
        Order.id,
        Order.total_price,
        Order.status,
        Order.created_at,
        Order.updated_at,
    ]

    column_searchable_list = [
        Order.id,
        Order.status,
    ]

    column_details_list = [
        Order.id,
        Order.total_price,
        Order.status,
        Order.user_id,
        Order.user,
        Order.items,
        Order.created_at,
        Order.updated_at,
    ]

    form_columns = [
        Order.total_price,
        Order.status,
        Order.user,
        Order.items,
    ]

    column_formatters = {
        Order.user: lambda m, a: (
            f"{m.user.first_name} {m.user.last_name}" if m.user else None
        ),
        Order.items: lambda m, a: [
            f"OrderItem {item.id}" if item else None for item in m.items
        ],
        Order.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        Order.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }

    column_formatters_detail = {
        Order.user: lambda m, a: (
            f"{m.user.first_name} {m.user.last_name}" if m.user else None
        ),
        Order.items: lambda m, a: [
            f"OrderItem {item.id}" if item else None for item in m.items
        ],
        Order.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        Order.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }
