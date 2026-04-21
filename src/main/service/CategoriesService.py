from loguru import logger
from src.main.service.model.Category import Category
from src.main.repository.CategoryRepository import CategoryRepository
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.ConflictException import ConflictException
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError
from src.main.utils.constants import DEFAULT_CATEGORY_NAME


class CategoriesService:
    """Service for category operations."""

    def __init__(self, repository: CategoryRepository = None):
        self.repository = repository or CategoryRepository()

    def get_all_categories(self) -> list[Category]:
        return self.repository.get_all()

    def create_category(self, name: str) -> Category:
        logger.info(f"Creating category name={name}")
        if not name or not name.strip():
            raise BadRequestException("Category name cannot be empty")
        existing = self.repository.get_by_name(name)
        if existing:
            raise ConflictException(f"Category '{name}' already exists")
        return self.repository.create(name)

    def delete_category(self, category_id: int) -> None:
        logger.info(f"Deleting category id={category_id}")
        category = self.repository.get_by_id(category_id)
        if category is None:
            raise NotFoundError(f"Category with id {category_id} not found")
        if category.name == DEFAULT_CATEGORY_NAME:
            raise BadRequestException(
                f"The '{DEFAULT_CATEGORY_NAME}' category cannot be deleted"
            )
        count = self.repository.count_products(category_id)
        if count > 0:
            raise ConflictException(
                f"Cannot delete category '{category.name}': {count} product(s) are assigned to it"
            )
        self.repository.delete_by_id(category_id)
