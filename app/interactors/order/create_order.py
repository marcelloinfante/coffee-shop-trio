import httpx

from fastapi import HTTPException, status

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.models.order import Order, OrderIn
from app.models.product import Product
from app.models.product_variation_link import ProductVariationLink
from app.models.variation import Variation
from app.models.order_item import OrderItem

from app.decorators.handle_http_exception import handle_http_exception
from app.logger import get_logger

logger = get_logger(__name__)


class CreateOrder:
    """Interactor for creating a new customer order.

    This interactor handles the complete order creation process including:
    - Validating products and variations
    - Calculating total price
    - Processing payment through external payment service
    - Creating order and order items in the database
    """

    @classmethod
    @handle_http_exception
    async def call(
        cls,
        order_in: OrderIn,
        session: AsyncSession,
        current_user: User,
        httpx_client: httpx.AsyncClient,
    ) -> Order:
        """Create a new order with payment processing.

        Args:
            order_in (OrderIn): The order input data containing items to be ordered.
            session (AsyncSession): The database session for performing operations.
            current_user (User): The authenticated user placing the order.
            httpx_client (httpx.AsyncClient): HTTP client for external API calls.

        Returns:
            Order: The created order object with all items.

        Raises:
            HTTPException: If product/variation not found (404), payment fails (402),
                         or payment service is unavailable (503).
        """
        total_price = 0.0
        order_items_data = []

        for item_in in order_in.items:
            product_stmt = select(Product).where(Product.id == item_in.product_id)
            product_result = await session.exec(product_stmt)
            product = product_result.first()

            if not product:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Product with id {item_in.product_id} not found",
                )

            variation_stmt = select(Variation).where(
                Variation.id == item_in.variation_id
            )
            variation_result = await session.exec(variation_stmt)
            variation = variation_result.first()

            if not variation:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Variation with id {item_in.variation_id} not found",
                )

            product_variation_stmt = select(ProductVariationLink).where(
                ProductVariationLink.product_id == product.id,
                ProductVariationLink.variation_id == variation.id,
            )
            product_variation_result = await session.exec(product_variation_stmt)
            product_variation_link = product_variation_result.first()

            if not product_variation_link:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=(
                        f"Variation with id {item_in.variation_id} "
                        f"is not available for product with id {item_in.product_id}"
                    ),
                )

            item_price = product.base_price + variation.price_change
            total_price += item_price

            order_items_data.append(
                {
                    "price": item_price,
                    "product_id": product.id,
                    "variation_id": variation.id,
                }
            )

        payment_url = "https://challenge.trio.dev/api/v1/payment"
        payment_payload = {"value": total_price}

        logger.info(
            "Requesting payment for user id=%s, total=%.2f",
            current_user.id,
            total_price,
        )
        try:
            payment_response = await httpx_client.post(
                payment_url, json=payment_payload
            )

            logger.info(
                "Payment service response: status=%s",
                payment_response.status_code,
            )
            logger.debug("Payment service body: %s", payment_response.json())

            if payment_response.status_code != 200:
                logger.warning(
                    "Payment failed for user id=%s: status=%s body=%s",
                    current_user.id,
                    payment_response.status_code,
                    payment_response.json(),
                )
                raise HTTPException(
                    status_code=status.HTTP_402_PAYMENT_REQUIRED,
                    detail=f"Payment failed: {payment_response.json()}",
                )

        except httpx.RequestError as e:
            logger.error("Payment service unavailable: %s", str(e))
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=f"Payment service unavailable: {str(e)}",
            )

        order = Order(
            user_id=current_user.id,
            total_price=total_price,
        )

        session.add(order)

        for item_data in order_items_data:
            order_item = OrderItem.model_validate(item_data)
            order_item.order_id = order.id

            session.add(order_item)

        await session.commit()
        await session.refresh(order)

        logger.info(
            "Order id=%s created for user id=%s with %d item(s), total=%.2f",
            order.id,
            current_user.id,
            len(order_items_data),
            total_price,
        )
        return order
