"""Menu API endpoints.

Provides routes for viewing the coffee shop menu with products and variations.
"""

from fastapi import APIRouter, Depends

from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.product import ProductMenuRead

from app.dependencies.get_session import get_session
from app.interactors.menu.view_menu import ViewMenu

router = APIRouter(prefix="/menu", tags=["menu"])


@router.get(
    "",
    response_model=list[ProductMenuRead],
    status_code=200,
    summary="View the menu",
    description="Return all available coffee shop products and their supported variations.",
    response_description="Menu products with available variations",
    responses={
        200: ProductMenuRead.openapi_response(
            "Menu products with available variations",
            example=[ProductMenuRead.openapi_example()],
        )
    },
)
async def view_menu(session: AsyncSession = Depends(get_session)):
    """View the menu with all available products and variations"""
    return await ViewMenu.call(session)
