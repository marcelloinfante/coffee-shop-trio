from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.product import Product
from app.decorators.handle_http_exception import handle_http_exception


class ViewMenu:
    @classmethod
    @handle_http_exception
    async def call(cls, session: AsyncSession) -> list[Product]:
        """
        Retrieve all products with their variations to display the menu
        """
        stmt = select(Product).options(selectinload(Product.variations))
        result = await session.exec(stmt)
        products = result.all()

        return products
