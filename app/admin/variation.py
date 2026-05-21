"""Admin panel view for Variation model.

Provides CRUD interface for managing product variations in the admin panel.
"""

from sqladmin import ModelView

from app.models.variation import Variation


class VariationAdmin(ModelView, model=Variation):
    """Admin view for managing Variation records.
    
    Provides interface for viewing and managing product variations
    (sizes, flavors, toppings) in the SQLAdmin admin panel.
    """
    icon = "fa-solid fa-sliders"

    column_list = [
        Variation.id,
        Variation.name,
        Variation.price_change,
        Variation.products,
        Variation.order_items,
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
        Variation.products,
        Variation.order_items,
        Variation.created_at,
        Variation.updated_at,
    ]

    form_columns = [
        Variation.name,
        Variation.price_change,
        Variation.products,
        Variation.order_items,
    ]

    column_labels = {}

    column_formatters = {
        Variation.products: lambda m, a: [
            product.name if product else None for product in m.products
        ],
        Variation.order_items: lambda m, a: [
            f"OrderItem {item.id}" if item else None for item in m.order_items
        ],
        Variation.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        Variation.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }

    column_formatters_detail = {
        Variation.products: lambda m, a: [
            product.name if product else None for product in m.products
        ],
        Variation.order_items: lambda m, a: [
            f"OrderItem {item.id}" if item else None for item in m.order_items
        ],
        Variation.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        Variation.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }
