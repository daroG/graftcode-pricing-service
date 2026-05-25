import json
import operator
from decimal import Decimal
from pathlib import Path
from typing import Any, Self

from pydantic import BaseModel

from pricing_service.domain import Product


class RuleModel(BaseModel):
    """Model representing a discount rule loaded from JSON."""

    name: str
    conditions: dict[str, Any]
    discount: Decimal


class DiscountRule:
    """Class representing a discount rule that can be applied to a product based on certain conditions."""

    OPERATORS = {
        '>=': operator.ge,
        '>': operator.gt,
        '<=': operator.le,
        '<': operator.lt,
        '==': operator.eq,
        '!=': operator.ne,
    }

    def __init__(
        self,
        name: str,
        conditions: dict[str, Any],
        discount: Decimal,
    ) -> None:
        self.name = name
        self.conditions = conditions
        self.discount = discount

    def calculate_discount(
        self,
        product: Product,
        context: dict[str, Any],
    ) -> Decimal:
        """
        Calculate the discount percentage for a given product and context based on the rule's conditions.

        Args:
            product (Product): The product for which to calculate the discount.
            context (dict[str, Any]): Additional context (e.g., quantity, customer_type, season).

        Returns:
            Decimal: The discount percentage.

        """
        if self._check_conditions(product, context):
            return self.discount
        return Decimal('0.00')

    def _check_conditions(
        self,
        product: Product,
        context: dict[str, Any],
    ) -> bool:
        for field, condition in self.conditions.items():
            # Najpierw szukamy w kontekście zamówienia, potem fallback do cech produktu
            value = context[field] if field in context else getattr(product, field, None)

            # Jeśli brakuje pola, reguła nie zostaje spełniona
            if value is None:
                return False

            if isinstance(condition, dict):
                for op_str, threshold in condition.items():
                    if not (op_func := self.OPERATORS.get(op_str)):
                        msg = f"Unsupported operator '{op_str}' in rule '{self.name}'"
                        raise ValueError(msg)
                    if not op_func(value, threshold):
                        return False
            elif value != condition:
                return False

        return True

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Self:
        """
        Create a DiscountRule instance from a dictionary loaded from JSON.

        Args:
            data (dict[str, Any]): The dictionary containing the rule data.

        Returns:
            DiscountRule: An instance of DiscountRule created from the provided data.

        """
        validated_data = RuleModel.model_validate(data)

        return cls(
            name=validated_data.name,
            conditions=validated_data.conditions,
            discount=validated_data.discount,
        )


def load_rules_from_json(file_path: str) -> list[DiscountRule]:
    """
    Load discount rules from a JSON file and return a list of DiscountRule instances.

    Args:
        file_path (str): The path to the JSON file containing the rules.

    Returns:
        list[DiscountRule]: A list of DiscountRule instances loaded from the file.

    """
    json_file_path = Path(file_path)
    if not json_file_path.is_file():
        msg = f"Rules file '{file_path}' not found."
        raise FileNotFoundError(msg)

    with json_file_path.open('r', encoding='utf-8') as json_file:
        rules_data = json.load(json_file)

    return [DiscountRule.from_dict(rule) for rule in rules_data]
