from sqladmin import ModelView

from app.models.product import Product


class ProductAdmin(ModelView, model=Product):
    icon = "fa-solid fa-coffee"

    column_list = [
        Product.id,
        Product.name,
        Product.base_price,
        Product.created_at,
        Product.updated_at,
    ]

    column_sortable_list = [
        Product.id,
        Product.name,
        Product.base_price,
        Product.created_at,
        Product.updated_at,
    ]

    column_searchable_list = [
        Product.id,
        Product.name,
    ]

    column_details_list = [
        Product.id,
        Product.name,
        Product.base_price,
        Product.created_at,
        Product.updated_at,
    ]

    form_columns = [
        Product.name,
        Product.base_price,
    ]

    form_create_rules = [
        "name",
        "base_price",
    ]

    form_edit_rules = [
        "name",
        "base_price",
    ]

    column_labels = {}

    column_formatters = {}

    column_formatters_detail = {}
