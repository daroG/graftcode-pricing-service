import logging
import uuid

# from graft_pypi_pricing_service.pricingservice import PricingService
# from graft_pypi_pricing_service.graft.pypi.pricing_service import GraftConfig
# GraftConfig.host = "ws://localhost/ws"
from pricing_service import PricingService


class OrderResult:
    """Model representing the result of an order creation."""

    def __init__(  # noqa: PLR0913
        self,
        order_id: str,
        product_id: str,
        quantity: int,
        customer_type: str,
        total_price: float,
        status: str,
    ) -> None:
        if quantity < 0:
            msg = 'Quantity must be greater than or equal to 0'
            raise ValueError(msg)

        self.order_id = order_id
        self.product_id = product_id
        self.quantity = quantity
        self.customer_type = customer_type
        self.total_price = total_price
        self.status = status

    def __repr__(self) -> str:
        return (
            f'OrderResult(order_id={self.order_id!r}, product_id={self.product_id!r}, '
            f'quantity={self.quantity!r}, customer_type={self.customer_type!r}, '
            f'total_price={self.total_price!r}, status={self.status!r})'
        )


class OrderService:
    """Service responsible for handling order-related operations, including order creation and management."""

    @staticmethod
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
        logger = logging.getLogger(__name__)
        try:
            pricing_result = PricingService.calculate_price(product_id, quantity, customer_type)
        except Exception as exc:
            msg = f'Failed to calculate price for product {product_id}'
            logger.exception(msg, exc_info=exc)
            raise

        order_id = str(uuid.uuid4())
        order = OrderResult(
            order_id=order_id,
            product_id=pricing_result.product_id,
            quantity=pricing_result.quantity,
            customer_type=customer_type,
            total_price=pricing_result.total_price,
            status='confirmed',
        )

        # In a real application, this is where you would save the order to a database.
        logger.info(
            'Order %s (Product: %s) has been created successfully.',
            order_id,
            product_id,
        )

        return order
