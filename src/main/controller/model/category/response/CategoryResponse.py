from pydantic import BaseModel
from src.main.service.model.Category import Category


class CategoryResponse(BaseModel):
    id: int
    name: str

    @staticmethod
    def from_(category: Category) -> "CategoryResponse":
        return CategoryResponse(id=category.id, name=category.name)
