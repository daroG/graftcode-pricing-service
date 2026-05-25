from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest

from core.models import PricingResult
from order_service.service import OrderCreationError, ORDERS_DB, place_order


@pytest.fixture(autouse=True)
def clear_orders_db():
    """Czyści bazę in-memory przed i po każdym teście."""
    ORDERS_DB.clear()
    yield
    ORDERS_DB.clear()


@patch('order_service.service.calculate_price')
def test_order_creation_success(mock_calculate_price: MagicMock):
    mock_calculate_price.return_value = PricingResult(
        product_id='laptop',
        unit_price=Decimal('5000.00'),
        quantity=2,
        discount_percent=Decimal('10.0'),
        total_price=Decimal('9000.00'),
    )

    result = place_order('laptop', 2, 'premium')

    assert result.status == 'confirmed'
    assert result.total_price == Decimal('9000.00')
    assert result.order_id in ORDERS_DB  # Zamówienie musi zostać zapisane
    mock_calculate_price.assert_called_once_with('laptop', 2, 'premium')


@patch('order_service.service.calculate_price')
def test_order_creation_fails_when_pricing_service_fails(
    mock_calculate_price: MagicMock,
):
    mock_calculate_price.side_effect = Exception('Pricing Service is down')

    with pytest.raises(OrderCreationError) as exc_info:
        place_order('laptop', 2, 'premium')

    assert 'Failed to calculate price for product' in str(exc_info.value)
    assert len(ORDERS_DB) == 0  # Zamówienie NIE MOŻE zostać zapisane
