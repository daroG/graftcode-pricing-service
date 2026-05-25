from typing import Protocol

from pricing_service.domain import Product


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
