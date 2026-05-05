import math
from pydantic import BaseModel
from typing import List
from src.main.controller.model.product.response.ProductResponse import ProductResponse
from src.main.controller.model.product.response.OrderByResponse import OrderByResponse


class PaginationMeta(BaseModel):
    page: int
    page_size: int
    total: int
    total_pages: int

    @staticmethod
    def from_(page: int, page_size: int, total: int) -> "PaginationMeta":
        return PaginationMeta(
            page=page,
            page_size=page_size,
            total=total,
            total_pages=math.ceil(total / page_size) if page_size > 0 else 0,
        )


class ProductListDataResponse(BaseModel):
    data: List[ProductResponse]
    pagination: PaginationMeta
    order_by: OrderByResponse
