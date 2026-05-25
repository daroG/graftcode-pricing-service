class PricingError(Exception):
    """Base exception for Pricing Service."""


class ProductNotFoundError(PricingError):
    """Exception raised when the requested product is not found in the catalog."""


class InvalidQuantityError(PricingError):
    """Exception raised when the requested quantity is invalid."""
