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


class PricingResult:
    """Model representing the result of a pricing calculation."""

    def __init__(
        self,
        product_id: str,
        unit_price: float,
        quantity: int,
        discount_percent: float,
        total_price: float,
    ) -> None:
        if quantity < 0:
            msg = 'Quantity must be greater than or equal to 0'
            raise ValueError(msg)
        if unit_price < 0:
            msg = 'Unit price must be greater than or equal to 0'
            raise ValueError(msg)

        self.product_id = product_id
        self.unit_price = unit_price
        self.quantity = quantity
        self.discount_percent = discount_percent
        self.total_price = total_price

    def __repr__(self) -> str:
        return (
            f'PricingResult(product_id={self.product_id!r}, unit_price={self.unit_price!r}, '
            f'quantity={self.quantity!r}, discount_percent={self.discount_percent!r}, '
            f'total_price={self.total_price!r})'
        )
