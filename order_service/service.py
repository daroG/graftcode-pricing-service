import logging
import uuid

from core.models import OrderResult
from pricing_service.service import calculate_price


logger = logging.getLogger(__name__)

ORDERS_DB: dict[str, OrderResult] = {}


class OrderCreationError(Exception):
    """Exception raised when there is an error during order creation."""


def place_order(product_id: str, quantity: int, customer_type: str) -> OrderResult:
    """
    Create an order by calculating the price using the Pricing Service and then saving the order details.

    Args:
        product_id (str): The unique identifier of the product being ordered.
        quantity (int): The quantity of the product being ordered.
        customer_type (str): The type of customer placing the order (e.g., "REGULAR", "PREMIUM").

    Returns:
        OrderResult: The result of the order creation, including order details and status.

    """
    try:
        pricing_result = calculate_price(product_id, quantity, customer_type)
    except Exception as exc:
        msg = f'Failed to calculate price for product {product_id}'
        raise OrderCreationError(msg) from exc

    order_id = str(uuid.uuid4())
    order = OrderResult.model_validate(
        {
            'order_id': order_id,
            'product_id': pricing_result.product_id,
            'quantity': pricing_result.quantity,
            'customer_type': customer_type,
            'total_price': pricing_result.total_price,
            'status': 'confirmed',
        },
    )

    ORDERS_DB[order_id] = order
    logger.info(
        'Order %s (Product: %s) has been created successfully.',
        order_id,
        product_id,
    )

    return order
