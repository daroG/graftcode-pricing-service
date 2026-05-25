from decimal import Decimal

from pricing_service.domain import Product


PRODUCTS_DB = {
    'laptop': Product(id='laptop', name='Laptop', price=Decimal('5000.00')),
    'mouse': Product(id='mouse', name='Mouse', price=Decimal('150.00')),
    'keyboard': Product(id='keyboard', name='Keyboard', price=Decimal('300.00')),
}
