from dataclasses import dataclass


@dataclass(frozen=True)
class ProductImage:
    """A product image row (primary or additional)."""

    id: int
    url: str
    is_primary: bool
