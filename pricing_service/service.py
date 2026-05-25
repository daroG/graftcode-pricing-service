from core.models import PricingResult
from pricing_service.data import PRODUCTS_DB
from pricing_service.rules import (
    BulkQuantityRule,
    PremiumCustomerRule,
)


ACTIVE_DISCOUNT_RULES = [BulkQuantityRule(), PremiumCustomerRule()]
MAX_DISCOUNT_CAP = 0.2  # Maximum total discount allowed (20%)


# Cannot build a package that uses PricingResult in this module.
def calculate_price(
    product_id: str,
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
    if quantity <= 0:
        msg = f'Quantity must be greater than 0, got {quantity}'
        raise ValueError(msg)

    product = PRODUCTS_DB.get(product_id)
    if not product:
        msg = f"Product '{product_id}' not found."
        raise ValueError(msg)

    total_discount = sum(
        (rule.calculate_discount(product, quantity, customer_type) for rule in ACTIVE_DISCOUNT_RULES),
        0.0,
    )

    total_discount = min(total_discount, MAX_DISCOUNT_CAP)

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
