import pytest
from unittest.mock import Mock
from datetime import datetime
from src.main.service.StockService import StockService
from src.main.service.model.Stock import Stock
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.ConflictException import ConflictException
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError


class TestStockService:
    @pytest.fixture
    def stock_service(self):
        mock_repository = Mock()
        return StockService(repository=mock_repository)

    @pytest.fixture
    def sample_stock(self):
        return Stock(product_id=1, quantity=50, updated_at=datetime(2024, 1, 1))

    def test_create_stock_ok(self, stock_service, sample_stock):
        stock_service.repository.create.return_value = sample_stock

        result = stock_service.create_stock(1, 50)

        assert result == sample_stock
        stock_service.repository.create.assert_called_once_with(1, 50)

    def test_create_stock_negative_quantity_raises_bad_request(self, stock_service):
        with pytest.raises(BadRequestException):
            stock_service.create_stock(1, -5)

        stock_service.repository.create.assert_not_called()

    def test_create_stock_zero_ok(self, stock_service):
        zero_stock = Stock(product_id=1, quantity=0, updated_at=datetime(2024, 1, 1))
        stock_service.repository.create.return_value = zero_stock

        result = stock_service.create_stock(1, 0)

        assert result.quantity == 0

    def test_get_stock_ok(self, stock_service, sample_stock):
        stock_service.repository.get_by_product_id.return_value = sample_stock

        result = stock_service.get_stock(1)

        assert result == sample_stock
        stock_service.repository.get_by_product_id.assert_called_once_with(1)

    def test_get_stock_not_found_raises_not_found(self, stock_service):
        stock_service.repository.get_by_product_id.return_value = None

        with pytest.raises(NotFoundError):
            stock_service.get_stock(999)

    def test_adjust_stock_increase_ok(self, stock_service):
        increased = Stock(product_id=1, quantity=60, updated_at=datetime(2024, 1, 2))
        stock_service.repository.adjust_increase.return_value = increased

        result = stock_service.adjust_stock(1, "increase", 10)

        assert result.quantity == 60
        stock_service.repository.adjust_increase.assert_called_once_with(1, 10)
        stock_service.repository.get_by_product_id.assert_not_called()

    def test_adjust_stock_decrease_ok(self, stock_service):
        decreased = Stock(product_id=1, quantity=45, updated_at=datetime(2024, 1, 2))
        stock_service.repository.adjust_decrease.return_value = decreased

        result = stock_service.adjust_stock(1, "decrease", 5)

        assert result.quantity == 45
        stock_service.repository.adjust_decrease.assert_called_once_with(1, 5)
        stock_service.repository.get_by_product_id.assert_not_called()

    def test_adjust_stock_invalid_operation_raises_bad_request(self, stock_service):
        with pytest.raises(BadRequestException):
            stock_service.adjust_stock(1, "add", 5)

    def test_adjust_stock_decrease_below_available_raises_conflict(
        self, stock_service, sample_stock
    ):
        stock_service.repository.adjust_decrease.return_value = None
        stock_service.repository.get_by_product_id.return_value = sample_stock

        with pytest.raises(ConflictException):
            stock_service.adjust_stock(1, "decrease", 9999)

        stock_service.repository.adjust_decrease.assert_called_once_with(1, 9999)
        stock_service.repository.get_by_product_id.assert_called_once_with(1)

    def test_adjust_stock_invalid_amount_raises_bad_request(self, stock_service):
        with pytest.raises(BadRequestException):
            stock_service.adjust_stock(1, "increase", 0)

        stock_service.repository.adjust_increase.assert_not_called()

    def test_adjust_stock_boolean_amount_raises_bad_request(self, stock_service):
        with pytest.raises(BadRequestException):
            stock_service.adjust_stock(1, "increase", True)

        stock_service.repository.adjust_increase.assert_not_called()

    def test_adjust_stock_not_found_increase_raises_not_found(self, stock_service):
        stock_service.repository.adjust_increase.return_value = None

        with pytest.raises(NotFoundError):
            stock_service.adjust_stock(999, "increase", 5)

    def test_adjust_stock_not_found_decrease_raises_not_found(self, stock_service):
        stock_service.repository.adjust_decrease.return_value = None
        stock_service.repository.get_by_product_id.return_value = None

        with pytest.raises(NotFoundError):
            stock_service.adjust_stock(999, "decrease", 5)

        stock_service.repository.adjust_decrease.assert_called_once_with(999, 5)
        stock_service.repository.get_by_product_id.assert_called_once_with(999)

    def test_delete_stock_ok(self, stock_service):
        stock_service.repository.delete_by_product_id.return_value = True

        stock_service.delete_stock(1)

        stock_service.repository.delete_by_product_id.assert_called_once_with(1)

    def test_delete_stock_not_found_raises_not_found(self, stock_service):
        stock_service.repository.delete_by_product_id.return_value = False

        with pytest.raises(NotFoundError):
            stock_service.delete_stock(999)
