from decimal import Decimal

from pydantic import BaseModel

from core.models import ProductId


class Product(BaseModel):
    """Model representing a product in the pricing service."""

    id: ProductId
    name: str
    price: Decimal
