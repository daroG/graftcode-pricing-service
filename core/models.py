from decimal import Decimal
from enum import StrEnum
from typing import Annotated

from annotated_types import Ge
from pydantic import BaseModel, Field


OrderId = Annotated[str, Field(description='Unique identifier for the order')]
ProductId = Annotated[str, Field(description='Unique identifier for the product')]
Quantity = Annotated[
    int,
    Ge(0),
    Field(description='Quantity of the product in the order'),
]
UnitPrice = Annotated[Decimal, Ge(0), Field(description='Unit price of the product')]


class CustomerType(StrEnum):
    """Enumeration for customer types."""

    REGULAR = 'regular'
    PREMIUM = 'premium'


class OrderStatus(StrEnum):
    """Enumeration for order statuses."""

    CONFIRMED = 'confirmed'
    REJECTED = 'rejected'
    DELIVERED = 'delivered'


class OrderResult(BaseModel):
    """Model representing the result of an order creation."""

    order_id: OrderId
    product_id: ProductId
    quantity: Quantity
    customer_type: CustomerType
    total_price: Decimal
    status: OrderStatus


class PricingResult(BaseModel):
    """Model representing the result of a pricing calculation."""

    product_id: ProductId
    unit_price: UnitPrice
    quantity: Quantity
    discount_percent: Decimal
    total_price: Decimal
