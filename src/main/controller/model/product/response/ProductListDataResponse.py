from pydantic import BaseModel
from typing import List
from src.main.controller.model.product.response.ProductResponse import ProductResponse


class ProductListDataResponse(BaseModel):
    data: List[ProductResponse]
