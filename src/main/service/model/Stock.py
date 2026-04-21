from datetime import datetime
from typing import Optional


class Stock:
    """Domain model for product stock."""

    def __init__(
        self, product_id: int, quantity: int, updated_at: Optional[datetime] = None
    ):
        self.product_id = product_id
        self.quantity = quantity
        self.updated_at = updated_at or datetime.utcnow()
