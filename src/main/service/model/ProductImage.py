from dataclasses import dataclass


@dataclass(frozen=True)
class ProductImage:
    """A product image row with stable id and gallery position (0 = catalog cover)."""

    id: int
    url: str
    display_order: int
