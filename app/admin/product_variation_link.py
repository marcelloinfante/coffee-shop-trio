from sqladmin import ModelView

from app.models.product_variation_link import ProductVariationLink


class ProductVariationLinkAdmin(ModelView, model=ProductVariationLink):
    icon = "fa-solid fa-link"

    column_list = [
        ProductVariationLink.product_id,
        ProductVariationLink.variation_id,
    ]

    column_sortable_list = [
        ProductVariationLink.product_id,
        ProductVariationLink.variation_id,
    ]

    column_searchable_list = [
        ProductVariationLink.product_id,
        ProductVariationLink.variation_id,
    ]

    column_details_list = [
        ProductVariationLink.product_id,
        ProductVariationLink.variation_id,
    ]

    form_columns = [
        ProductVariationLink.product_id,
        ProductVariationLink.variation_id,
    ]

    form_create_rules = [
        "product_id",
        "variation_id",
    ]

    form_edit_rules = [
        "product_id",
        "variation_id",
    ]

    column_labels = {
        ProductVariationLink.product_id: "Product",
        ProductVariationLink.variation_id: "Variation",
    }

    column_formatters = {}

    column_formatters_detail = {}
