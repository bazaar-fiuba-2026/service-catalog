from pydantic import BaseModel, Field
from datetime import datetime

from src.main.utils.round_helper import round_up_2
from src.main.service.model.Product import Product


class ProductResponse(BaseModel):
    id: int
    sellerId: int
    title: str
    description: str
    price: float = Field(..., json_schema_extra={"example": 0.01})
    createdAt: datetime
    updatedAt: datetime

    @staticmethod
    def from_(product: Product) -> "ProductResponse":
        return ProductResponse(
            id=product.id,
            sellerId=product.seller_id,
            title=product.title,
            description=product.description,
            price=round_up_2(product.price),
            createdAt=product.created_at,
            updatedAt=product.updated_at,
        )
