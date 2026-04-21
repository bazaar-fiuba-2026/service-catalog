from fastapi import APIRouter, Depends
from src.main.controller.model.category.request.CategoryRequest import CategoryRequest
from src.main.controller.model.category.response.CategoryResponse import (
    CategoryResponse,
)
from src.main.controller.model.category.response.CategoryDataResponse import (
    CategoryDataResponse,
)
from src.main.controller.model.category.response.CategoryListDataResponse import (
    CategoryListDataResponse,
)
from src.main.service.CategoriesService import CategoriesService

router = APIRouter(prefix="/categories", tags=["categories"])


def get_categories_service() -> CategoriesService:
    return CategoriesService()


@router.get("", response_model=CategoryListDataResponse, status_code=200)
def get_all_categories(service: CategoriesService = Depends(get_categories_service)):
    categories = service.get_all_categories()
    return CategoryListDataResponse(
        data=[CategoryResponse.from_(c) for c in categories]
    )


@router.post("", response_model=CategoryDataResponse, status_code=201)
def create_category(
    request: CategoryRequest,
    service: CategoriesService = Depends(get_categories_service),
):
    category = service.create_category(request.name)
    return CategoryDataResponse(data=CategoryResponse.from_(category))


@router.delete("/{id}", response_model=None, status_code=204)
def delete_category(
    id: int, service: CategoriesService = Depends(get_categories_service)
):
    service.delete_category(id)
