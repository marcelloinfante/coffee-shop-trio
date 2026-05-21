"""Admin panel view for User model.

Provides CRUD interface for managing users in the admin panel.
"""

from sqladmin import ModelView

from app.models.user import User

from app.utils.encrypt_password import encrypt_password


class UserAdmin(ModelView, model=User):
    """Admin view for managing User records.

    Provides interface for viewing and managing user accounts
    in the SQLAdmin admin panel.
    """

    icon = "fa-solid fa-user"

    column_list = [
        User.id,
        User.role,
        User.email,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
        User.orders,
    ]

    column_sortable_list = [
        User.id,
        User.role,
        User.email,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
        User.orders,
    ]

    column_searchable_list = [
        User.id,
        User.role,
        User.email,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
    ]

    column_details_list = [
        User.id,
        User.role,
        User.email,
        User.first_name,
        User.last_name,
        User.created_at,
        User.updated_at,
        User.orders,
    ]

    form_columns = [
        User.id,
        User.role,
        User.email,
        User.hashed_password,
        User.first_name,
        User.last_name,
        User.orders,
    ]

    form_create_rules = [
        "role",
        "email",
        "first_name",
        "last_name",
        "hashed_password",
    ]

    form_edit_rules = [
        "role",
        "first_name",
        "last_name",
        "orders",
    ]

    column_labels = {User.hashed_password: "Password"}

    column_formatters = {
        User.orders: lambda m, a: [
            f"Order {order.id}" if order else None for order in m.orders
        ],
        User.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        User.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }

    column_formatters_detail = {
        User.orders: lambda m, a: [
            f"Order {order.id}" if order else None for order in m.orders
        ],
        User.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        User.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }

    async def on_model_change(self, data, model, is_created, request) -> None:
        if is_created:
            data["hashed_password"] = encrypt_password(data["hashed_password"])
