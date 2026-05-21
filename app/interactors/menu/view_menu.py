from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.product import Product
from app.decorators.handle_http_exception import handle_http_exception
from app.logger import get_logger

logger = get_logger(__name__)


class ViewMenu:
    """Interactor for retrieving the complete menu.
    
    This interactor fetches all products along with their available variations,
    providing the complete menu data for display to customers.
    """
    
    @classmethod
    @handle_http_exception
    async def call(cls, session: AsyncSession) -> list[Product]:
        """Retrieve all products with their variations to display the menu.
        
        Args:
            session (AsyncSession): The database session for performing the query.
            
        Returns:
            list[Product]: A list of all products with their variations eagerly loaded.
        """
        stmt = select(Product).options(selectinload(Product.variations))
        result = await session.exec(stmt)
        products = result.all()

        logger.debug("Menu fetched: %d products returned", len(products))
        return products
