import json
from decimal import Decimal
from typing import Any

import pytest
from pydantic import ValidationError

from pricing_service.rules import DiscountRule, load_rules_from_json


class Product:
    def __init__(self, **kwargs: Any) -> None:
        for key, value in kwargs.items():
            setattr(self, key, value)


@pytest.fixture
def base_product() -> Product:
    return Product(category='electronics', price=1000.0)


@pytest.fixture
def exact_match_rule() -> DiscountRule:
    return DiscountRule(
        name='VIP Customer',
        conditions={'customer_type': 'VIP'},
        discount=Decimal('15.00'),
    )


@pytest.fixture
def operator_rule() -> DiscountRule:
    return DiscountRule(
        name='High Value Order',
        conditions={'quantity': {'>=': 10, '<': 50}},
        discount=Decimal('5.00'),
    )


def test_calculate_discount_returns_expected_value_when_context_condition_is_met(
    exact_match_rule: DiscountRule,
    base_product: Product,
) -> None:
    context = {'customer_type': 'VIP'}

    result = exact_match_rule.calculate_discount(base_product, context)

    assert result == Decimal('15.00')


def test_calculate_discount_returns_zero_when_context_condition_is_not_met(
    exact_match_rule: DiscountRule,
    base_product: Product,
) -> None:
    context = {'customer_type': 'REGULAR'}

    result = exact_match_rule.calculate_discount(base_product, context)

    assert result == Decimal('0.00')


def test_calculate_discount_returns_expected_value_when_product_fallback_condition_is_met(
    base_product: Product,
) -> None:
    rule = DiscountRule(
        name='Electronics Discount',
        conditions={'category': 'electronics'},
        discount=Decimal('10.00'),
    )

    result = rule.calculate_discount(base_product, context={})

    assert result == Decimal('10.00')


def test_calculate_discount_returns_zero_when_required_field_is_missing_in_context_and_product(
    exact_match_rule: DiscountRule,
    base_product: Product,
) -> None:
    result = exact_match_rule.calculate_discount(base_product, context={})

    assert result == Decimal('0.00')


@pytest.mark.parametrize(
    ['quantity', 'expected_discount'],
    [
        (10, Decimal('5.00')),
        (25, Decimal('5.00')),
        (49, Decimal('5.00')),
        (9, Decimal('0.00')),
        (50, Decimal('0.00')),
    ],
)
def test_calculate_discount_evaluates_multiple_operators_correctly(
    operator_rule: DiscountRule,
    base_product: Product,
    quantity: int,
    expected_discount: Decimal,
) -> None:
    context = {'quantity': quantity}

    result = operator_rule.calculate_discount(base_product, context)

    assert result == expected_discount


def test_check_conditions_raises_value_error_for_unsupported_operator(
    base_product: Product,
) -> None:
    rule = DiscountRule(
        name='Invalid Rule',
        conditions={'quantity': {'=>': 10}},
        discount=Decimal('5.00'),
    )
    context = {'quantity': 15}

    with pytest.raises(ValueError, match="Unsupported operator '=>' in rule 'Invalid Rule'"):
        rule.calculate_discount(base_product, context)


def test_from_dict_creates_valid_instance_from_dictionary() -> None:
    data = {
        'name': 'Summer Sale',
        'conditions': {'season': 'summer'},
        'discount': '20.50',
    }

    rule = DiscountRule.from_dict(data)

    assert rule.name == 'Summer Sale'
    assert rule.conditions == {'season': 'summer'}
    assert rule.discount == Decimal('20.50')


def test_from_dict_raises_validation_error_when_required_fields_are_missing() -> None:
    data = {
        'name': 'Incomplete Rule',
        'discount': '10.00',
    }

    with pytest.raises(ValidationError):
        DiscountRule.from_dict(data)


def test_from_dict_raises_validation_error_when_discount_is_invalid() -> None:
    data = {
        'name': 'Invalid Discount',
        'conditions': {},
        'discount': 'not_a_number',
    }

    with pytest.raises(ValidationError):
        DiscountRule.from_dict(data)


def test_load_rules_from_json_parses_valid_file_and_returns_instances(tmp_path: Any) -> None:
    rules_data = [
        {'name': 'Rule 1', 'conditions': {'a': 1}, 'discount': '5.00'},
        {'name': 'Rule 2', 'conditions': {'b': 2}, 'discount': '10.00'},
    ]
    file_path = tmp_path / 'rules.json'
    file_path.write_text(json.dumps(rules_data), encoding='utf-8')

    rules = load_rules_from_json(str(file_path))

    assert len(rules) == 2
    assert isinstance(rules[0], DiscountRule)
    assert rules[0].name == 'Rule 1'
    assert rules[0].discount == Decimal('5.00')
    assert rules[1].name == 'Rule 2'
    assert rules[1].discount == Decimal('10.00')


def test_load_rules_from_json_raises_file_not_found_error_for_non_existent_file() -> None:
    invalid_path = 'non_existent_file.json'

    with pytest.raises(FileNotFoundError, match=f"Rules file '{invalid_path}' not found."):
        load_rules_from_json(invalid_path)
