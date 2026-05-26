from typing import Protocol


class Product:
    """Model representing a product in the pricing service."""

    def __init__(self, id: str, name: str, price: float) -> None:  # noqa: A002
        self.id = id
        self.name = name
        self.price = price


class DiscountRule(Protocol):
    """Protocol for discount rules. Each rule must implement the calculate_discount method."""

    def calculate_discount(self, product: Product, quantity: int, customer_type: str) -> float:
        """
        Calculate the discount percentage for a given product and order context.

        Args:
            product (Product): The product being evaluated.
            quantity (int): The quantity of the product being ordered.
            customer_type (str): The type of customer placing the order.

        Returns:
            float: The discount percentage (e.g., 0.10 for 10% discount).

        """


class PremiumCustomerRule:
    """Example rule that gives a 10% discount to premium customers."""

    def calculate_discount(self, product: Product, quantity: int, customer_type: str) -> float:
        """
        Calculate discount based on customer type.

        Args:
            product (Product): The product being evaluated.
            quantity (int): The quantity of the product being ordered.
            customer_type (str): The type of customer placing the order.

        Returns:
            float: The discount percentage (e.g., 0.10 for 10% discount).

        """
        if customer_type.lower() == 'premium':
            return 0.10
        return 0.00


class BulkQuantityRule:
    """Example rule that gives a 5% discount for orders of 10 or more items."""

    def calculate_discount(self, product: Product, quantity: int, customer_type: str) -> float:
        """
        Calculate discount based on order quantity.

        Args:
            product (Product): The product being evaluated.
            quantity (int): The quantity of the product being ordered.
            customer_type (str): The type of customer placing the order.

        Returns:
            float: The discount percentage (e.g., 0.05 for 5% discount).

        """
        if quantity >= 10:
            return 0.05
        return 0.00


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


class ProcuctRepository:
    """Repository for managing product data. In a real application, this would interface with a database."""

    PRODUCTS_DB = [
        ('laptop', Product(id='laptop', name='Laptop', price=5000.00)),
        ('mouse', Product(id='mouse', name='Mouse', price=150.00)),
        ('keyboard', Product(id='keyboard', name='Keyboard', price=300.00)),
    ]

    @staticmethod
    def get_product_by_id(product_id: str) -> Product:
        """
        Retrieve a product by its unique identifier.

        Args:
            product_id (str): The unique identifier of the product.

        Returns:
            Product: The product corresponding to the given ID.

        Raises:
            KeyError: If the product ID does not exist in the repository.

        """
        return Product(id='laptop', name='Laptop', price=5000.00)


class PricingService:
    """Service responsible for calculating product prices with discounts based on active rules."""

    def calculate_price(
        self: str,
        quantity: int,
        customer_type: str,
    ) -> PricingResult:
        """
        Calculate the final price for a product applying active discount rules.

        This function will be exposed via Graftcode Gateway.

        Args:
            product_id (str): The unique identifier of the product.
            quantity (int): The quantity of the product being ordered.
            customer_type (str): The type of customer placing the order (e.g., "REGULAR", "PREMIUM").

        Returns:
            PricingResult: The result of the pricing calculation, including total price and discount details.

        """
        active_rules = [BulkQuantityRule(), PremiumCustomerRule()]
        max_discount_cap = 0.2

        if quantity <= 0:
            msg = f'Quantity must be greater than 0, got {quantity}'
            raise ValueError(msg)

        product = ProcuctRepository.get_product_by_id(self)
        if not product:
            msg = f"Product '{self}' not found."
            raise ValueError(msg)

        total_discount = sum(
            (rule.calculate_discount(product, quantity, customer_type) for rule in active_rules),
            0.0,
        )

        total_discount = min(total_discount, max_discount_cap)

        base_total_price = product.price * quantity
        discount_amount = base_total_price * total_discount
        final_total_price = base_total_price - discount_amount

        final_total_price = round(final_total_price, 2)

        discount_percent = round(total_discount * float(100), 2)

        return PricingResult(
            product_id=product.id,
            unit_price=product.price,
            quantity=quantity,
            discount_percent=discount_percent,
            total_price=final_total_price,
        )
