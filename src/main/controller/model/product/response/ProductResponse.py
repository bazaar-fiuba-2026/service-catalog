from typing import Optional
from pydantic import BaseModel, Field
from datetime import datetime

from src.main.utils.round_helper import round_up_2
from src.main.service.model.Product import Product
from src.main.controller.model.product.response.ProductImageItemResponse import (
    ProductImageItemResponse,
)


class CategoryInProductResponse(BaseModel):
    id: int
    name: str


class ProductResponse(BaseModel):
    id: int
    seller_id: str
    title: str
    description: str
    price: float = Field(..., json_schema_extra={"example": 0.01})
    images: list[ProductImageItemResponse]
    category: Optional[CategoryInProductResponse]
    stock: Optional[int]
    seller_enabled: bool
    admin_enabled: bool
    created_at: datetime
    updated_at: datetime

    @staticmethod
    def from_(product: Product) -> "ProductResponse":
        category = None
        if product.category_id is not None and product.category_name is not None:
            category = CategoryInProductResponse(
                id=product.category_id, name=product.category_name
            )
        return ProductResponse(
            id=product.id,
            seller_id=product.seller_id,
            title=product.title,
            description=product.description,
            price=round_up_2(product.price),
            images=[ProductImageItemResponse.from_(im) for im in product.images],
            category=category,
            stock=product.stock,
            seller_enabled=product.seller_enabled,
            admin_enabled=product.admin_enabled,
            created_at=product.created_at,
            updated_at=product.updated_at,
        )
