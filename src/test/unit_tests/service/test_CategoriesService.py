import pytest
from unittest.mock import Mock
from src.main.service.CategoriesService import CategoriesService
from src.main.service.model.Category import Category
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.ConflictException import ConflictException
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError


class TestCategoriesService:
    @pytest.fixture
    def categories_service(self):
        mock_repository = Mock()
        return CategoriesService(repository=mock_repository)

    @pytest.fixture
    def sample_category(self):
        return Category(id=2, name="Electrónica")

    def test_get_all_categories_ok(self, categories_service, sample_category):
        categories_service.repository.get_all.return_value = [sample_category]

        result = categories_service.get_all_categories()

        assert result == [sample_category]
        categories_service.repository.get_all.assert_called_once()

    def test_get_all_categories_empty(self, categories_service):
        categories_service.repository.get_all.return_value = []

        result = categories_service.get_all_categories()

        assert result == []

    def test_create_category_ok(self, categories_service, sample_category):
        categories_service.repository.get_by_name.return_value = None
        categories_service.repository.create.return_value = sample_category

        result = categories_service.create_category("Electrónica")

        assert result == sample_category
        categories_service.repository.create.assert_called_once_with("Electrónica")

    def test_create_category_empty_name_raises_bad_request(self, categories_service):
        with pytest.raises(BadRequestException):
            categories_service.create_category("")

    def test_create_category_whitespace_name_raises_bad_request(
        self, categories_service
    ):
        with pytest.raises(BadRequestException):
            categories_service.create_category("   ")

    def test_create_category_duplicate_raises_conflict(
        self, categories_service, sample_category
    ):
        categories_service.repository.get_by_name.return_value = sample_category

        with pytest.raises(ConflictException):
            categories_service.create_category("Electrónica")

        categories_service.repository.create.assert_not_called()

    def test_delete_category_ok(self, categories_service, sample_category):
        categories_service.repository.get_by_id.return_value = sample_category
        categories_service.repository.count_products.return_value = 0

        categories_service.delete_category(sample_category.id)

        categories_service.repository.delete_by_id.assert_called_once_with(
            sample_category.id
        )

    def test_delete_category_not_found_raises_not_found(self, categories_service):
        categories_service.repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            categories_service.delete_category(999)

        categories_service.repository.delete_by_id.assert_not_called()

    def test_delete_otros_category_raises_bad_request(self, categories_service):
        otros = Category(id=1, name="Otros")
        categories_service.repository.get_by_id.return_value = otros

        with pytest.raises(BadRequestException):
            categories_service.delete_category(1)

        categories_service.repository.delete_by_id.assert_not_called()

    def test_delete_category_with_products_raises_conflict(
        self, categories_service, sample_category
    ):
        categories_service.repository.get_by_id.return_value = sample_category
        categories_service.repository.count_products.return_value = 3

        with pytest.raises(ConflictException):
            categories_service.delete_category(sample_category.id)

        categories_service.repository.delete_by_id.assert_not_called()
