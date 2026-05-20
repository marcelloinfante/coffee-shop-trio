from sqladmin import ModelView

from app.models.order_item import OrderItem


class OrderItemAdmin(ModelView, model=OrderItem):
    icon = "fa-solid fa-list"

    column_list = [
        OrderItem.id,
        OrderItem.price,
        OrderItem.order_id,
        OrderItem.product_id,
        OrderItem.variation_id,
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
        OrderItem.order_id,
        OrderItem.product_id,
        OrderItem.variation_id,
        OrderItem.created_at,
        OrderItem.updated_at,
    ]

    form_columns = [
        OrderItem.price,
        OrderItem.order_id,
        OrderItem.product_id,
        OrderItem.variation_id,
    ]

    form_create_rules = [
        "price",
        "order_id",
        "product_id",
        "variation_id",
    ]

    form_edit_rules = [
        "price",
    ]

    column_labels = {
        OrderItem.order_id: "Order",
        OrderItem.product_id: "Product",
        OrderItem.variation_id: "Variation",
    }

    column_formatters = {}

    column_formatters_detail = {}
