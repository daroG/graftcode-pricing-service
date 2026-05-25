class Product:
    """Model representing a product in the pricing service."""

    def __init__(self, id: str, name: str, price: float) -> None:  # noqa: A002
        self.id = id
        self.name = name
        self.price = price
