from datetime import datetime
from typing import Optional


class Product:
    """Domain model of a product."""

    def __init__(
        self,
        seller_id: str,
        title: str,
        description: str,
        price: float,
        id: Optional[int] = None,
        image_url: Optional[str] = None,
        category_id: Optional[int] = None,
        category_name: Optional[str] = None,
        stock: Optional[int] = None,
        seller_enabled: bool = True,
        admin_enabled: bool = True,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None,
    ):
        self.id = id
        self.seller_id = seller_id
        self.title = title
        self.description = description
        self.price = price
        self.image_url = image_url
        self.category_id = category_id
        self.category_name = category_name
        self.stock = stock
        self.seller_enabled = seller_enabled
        self.admin_enabled = admin_enabled
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
