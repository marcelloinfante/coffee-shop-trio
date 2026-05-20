from sqladmin import ModelView

from app.models.order import Order


class OrderAdmin(ModelView, model=Order):
    icon = "fa-solid fa-shopping-cart"

    column_list = [
        Order.id,
        Order.total_price,
        Order.status,
        Order.user_id,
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
        Order.created_at,
        Order.updated_at,
    ]

    form_columns = [
        Order.total_price,
        Order.status,
        Order.user_id,
    ]

    form_create_rules = [
        "total_price",
        "status",
        "user_id",
    ]

    form_edit_rules = [
        "total_price",
        "status",
    ]

    column_labels = {
        Order.user_id: "User",
    }

    column_formatters = {}

    column_formatters_detail = {}
