from decimal import Decimal, ROUND_HALF_UP

from core.exceptions import InvalidQuantityError, ProductNotFoundError
from core.models import PricingResult, ProductId
from pricing_service.data import PRODUCTS_DB
from pricing_service.rules import (
    load_rules_from_json,
)


ACTIVE_DISCOUNT_RULES = load_rules_from_json('rules.json')
MAX_DISCOUNT_CAP = Decimal('0.20')  # Maximum total discount allowed (20%)


def calculate_price(
    product_id: ProductId,
    quantity: int,
    customer_type: str,
) -> PricingResult:
    """
    Calculate the final price for a product applying active discount rules.

    This function will be exposed via Graftcode Gateway.

    Args:
        product_id (ProductId): The unique identifier of the product.
        quantity (int): The quantity of the product being ordered.
        customer_type (str): The type of customer placing the order (e.g., "REGULAR", "PREMIUM").

    Returns:
        PricingResult: The result of the pricing calculation, including total price and discount details.

    """
    if quantity <= 0:
        msg = f'Quantity must be greater than 0, got {quantity}'
        raise InvalidQuantityError(msg)

    product = PRODUCTS_DB.get(product_id)
    if not product:
        msg = f"Product '{product_id}' not found."
        raise ProductNotFoundError(msg)

    order_context = {
        'quantity': quantity,
        'customer_type': customer_type,
    }

    total_discount = sum(
        (rule.calculate_discount(product, order_context) for rule in ACTIVE_DISCOUNT_RULES),
        Decimal('0.00'),
    )

    total_discount = min(total_discount, MAX_DISCOUNT_CAP)

    base_total_price = product.price * quantity
    discount_amount = base_total_price * total_discount
    final_total_price = base_total_price - discount_amount

    final_total_price = final_total_price.quantize(
        Decimal('0.01'),
        rounding=ROUND_HALF_UP,
    )

    discount_percent = (total_discount * Decimal(100)).quantize(
        Decimal('0.1'),
        rounding=ROUND_HALF_UP,
    )

    return PricingResult.model_validate(
        {
            'product_id': product.id,
            'unit_price': product.price,
            'quantity': quantity,
            'discount_percent': discount_percent,
            'total_price': final_total_price,
        },
    )
