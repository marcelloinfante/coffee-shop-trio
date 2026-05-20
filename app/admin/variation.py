from sqladmin import ModelView

from app.models.variation import Variation


class VariationAdmin(ModelView, model=Variation):
    icon = "fa-solid fa-sliders"

    column_list = [
        Variation.id,
        Variation.name,
        Variation.price_change,
        Variation.created_at,
        Variation.updated_at,
    ]

    column_sortable_list = [
        Variation.id,
        Variation.name,
        Variation.price_change,
        Variation.created_at,
        Variation.updated_at,
    ]

    column_searchable_list = [
        Variation.id,
        Variation.name,
    ]

    column_details_list = [
        Variation.id,
        Variation.name,
        Variation.price_change,
        Variation.created_at,
        Variation.updated_at,
    ]

    form_columns = [
        Variation.name,
        Variation.price_change,
    ]

    form_create_rules = [
        "name",
        "price_change",
    ]

    form_edit_rules = [
        "name",
        "price_change",
    ]

    column_labels = {}

    column_formatters = {}

    column_formatters_detail = {}
