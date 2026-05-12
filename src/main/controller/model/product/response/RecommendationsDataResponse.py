from pydantic import BaseModel

from src.main.controller.model.product.response.ProductResponse import ProductResponse


class RecommendationsResponse(BaseModel):
    recommendations: list[ProductResponse]


class RecommendationsDataResponse(BaseModel):
    data: RecommendationsResponse
