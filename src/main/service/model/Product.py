from datetime import datetime
from typing import Optional


class Product:
    """Domain model of a product."""

    def __init__(
        self,
        seller_id: int,
        title: str,
        description: str,
        price: float,
        id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ):
        self.id = id
        self.seller_id = seller_id
        self.title = title
        self.description = description
        self.price = price
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
