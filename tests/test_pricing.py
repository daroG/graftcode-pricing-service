from decimal import Decimal

import pytest

# Zakładamy strukturę importów wg naszego planu
from core.exceptions import InvalidQuantityError, ProductNotFoundError
from pricing_service.rules import DiscountRule
from pricing_service.service import (
    ACTIVE_DISCOUNT_RULES,
    calculate_price,
)


def test_price_calculation_regular_customer_no_discount():
    # laptop: price 5000
    result = calculate_price('laptop', 1, 'regular')

    assert result.total_price == Decimal('5000.00')
    assert result.discount_percent == Decimal('0.0')
    assert result.quantity == 1


def test_discount_calculation_premium_customer():
    # mouse: price 150, premium discount 10%
    result = calculate_price('mouse', 2, 'premium')

    # 2 * 150 = 300; 300 * 0.9 = 270
    assert result.total_price == Decimal('270.00')
    assert result.discount_percent == Decimal('10.0')


def test_discount_calculation_bulk_quantity_and_premium_combined():
    # keyboard: price 300, premium (10%) + bulk >= 10 (5%) = 15% discount
    result = calculate_price('keyboard', 10, 'premium')

    # 10 * 300 = 3000; 3000 * 0.85 = 2550
    assert result.total_price == Decimal('2550.00')
    assert result.discount_percent == Decimal('15.0')


def test_discount_cap_at_20_percent():
    test_rule = DiscountRule(
        name='Test Massive Discount',
        conditions={},
        discount=Decimal('0.50'),
    )
    ACTIVE_DISCOUNT_RULES.append(test_rule)

    try:
        # laptop (5000), premium (10%) + test (50%) = 60%, but maximum discount is 20%
        result = calculate_price('laptop', 1, 'premium')

        # 5000 * 0.8 = 4000
        assert result.total_price == Decimal('4000.00')
        assert result.discount_percent == Decimal('20.0')
    finally:
        ACTIVE_DISCOUNT_RULES.remove(test_rule)


def test_invalid_product_raises_error():
    with pytest.raises(ProductNotFoundError) as exc_info:
        calculate_price('not_existing_product', 1, 'regular')

    assert 'not found' in str(exc_info.value)


def test_invalid_quantity_raises_error():
    with pytest.raises(InvalidQuantityError):
        calculate_price('laptop', 0, 'regular')
