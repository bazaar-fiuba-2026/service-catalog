from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime

from src.main.utils.round_helper import round_up_2
from src.main.service.model.Product import Product


class CategoryInProductResponse(BaseModel):
    id: int
    name: str


class ProductResponse(BaseModel):
    id: int
    sellerId: str
    title: str
    description: str
    price: float = Field(..., json_schema_extra={"example": 0.01})
    imageUrl: Optional[str]
    category: Optional[CategoryInProductResponse]
    stock: Optional[int]
    enabled: bool
    createdAt: datetime
    updatedAt: datetime

    @staticmethod
    def from_(product: Product) -> "ProductResponse":
        category = None
        if product.category_id is not None and product.category_name is not None:
            category = CategoryInProductResponse(
                id=product.category_id, name=product.category_name
            )
        return ProductResponse(
            id=product.id,
            sellerId=product.seller_id,
            title=product.title,
            description=product.description,
            price=round_up_2(product.price),
            imageUrl=product.image_url,
            category=category,
            stock=product.stock,
            enabled=product.enabled,
            createdAt=product.created_at,
            updatedAt=product.updated_at,
        )
