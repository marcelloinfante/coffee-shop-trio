"""Admin panel view for Product model.

Provides CRUD interface for managing products in the admin panel.
"""

from sqladmin import ModelView

from app.models.product import Product


class ProductAdmin(ModelView, model=Product):
    """Admin view for managing Product records.
    
    Provides interface for viewing and managing menu products
    in the SQLAdmin admin panel.
    """
    icon = "fa-solid fa-coffee"

    column_list = [
        Product.id,
        Product.name,
        Product.base_price,
        Product.variations,
        Product.order_items,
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
        Product.variations,
        Product.order_items,
        Product.created_at,
        Product.updated_at,
    ]

    form_columns = [
        Product.name,
        Product.base_price,
        Product.variations,
        Product.order_items,
    ]

    column_labels = {}

    column_formatters = {
        Product.variations: lambda m, a: [
            variation.name if variation else None for variation in m.variations
        ],
        Product.order_items: lambda m, a: [
            f"OrderItem {item.id}" if item else None for item in m.order_items
        ],
        Product.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        Product.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }

    column_formatters_detail = {
        Product.variations: lambda m, a: [
            variation.name if variation else None for variation in m.variations
        ],
        Product.order_items: lambda m, a: [
            f"OrderItem {item.id}" if item else None for item in m.order_items
        ],
        Product.created_at: lambda m, a: (
            m.created_at.strftime("%B %d, %Y, %I:%M %p") if m.created_at else None
        ),
        Product.updated_at: lambda m, a: (
            m.updated_at.strftime("%B %d, %Y, %I:%M %p") if m.updated_at else None
        ),
    }
