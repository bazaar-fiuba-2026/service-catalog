from pydantic import BaseModel
from src.main.controller.model.category.response.CategoryResponse import (
    CategoryResponse,
)


class CategoryListDataResponse(BaseModel):
    data: list[CategoryResponse]
