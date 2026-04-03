from pydantic import BaseModel
from src.main.controller.model.product.response.ProductResponse import ProductResponse


class ProductDataResponse(BaseModel):
    data: ProductResponse
