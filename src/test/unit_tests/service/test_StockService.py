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
        mock_product_repository = Mock()
        mock_notifications_client = Mock()
        mock_users_client = Mock()
        # Default: product lookup returns something, so the notify helper does fire.
        mock_product_repository.get_by_id.return_value = Mock(
            title="Sample Product", seller_id="seller-x"
        )
        # Default: username -> UUID resolution succeeds.
        mock_users_client.get_user_uuid.return_value = (
            "11111111-2222-3333-4444-555555555555"
        )
        return StockService(
            repository=mock_repository,
            product_repository=mock_product_repository,
            notifications_client=mock_notifications_client,
            users_client=mock_users_client,
        )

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

    # --- Notifications fire-and-forget behavior ---

    def test_adjust_decrease_fires_notification(self, stock_service):
        updated = Stock(product_id=7, quantity=3, updated_at=datetime(2024, 1, 2))
        stock_service.repository.adjust_decrease.return_value = updated

        stock_service.adjust_stock(7, "decrease", 2)

        # Resolvemos username -> UUID antes de notificar para que matchee con los
        # devices que el mobile registra usando el UUID del JWT.
        stock_service.users_client.get_user_uuid.assert_called_once_with("seller-x")
        stock_service.notifications_client.notify_stock_update.assert_called_once()
        kwargs = stock_service.notifications_client.notify_stock_update.call_args.kwargs
        assert kwargs["product_id"] == "7"
        assert kwargs["product_title"] == "Sample Product"
        assert kwargs["seller_id"] == "11111111-2222-3333-4444-555555555555"
        assert kwargs["current_stock"] == 3

    def test_notification_skipped_when_uuid_resolution_fails(self, stock_service):
        # Si el users service no responde o el seller no existe, salteamos el
        # dispatch (mandar con username garantiza delivered=false porque los
        # devices estan guardados por UUID).
        updated = Stock(product_id=7, quantity=3, updated_at=datetime(2024, 1, 2))
        stock_service.repository.adjust_decrease.return_value = updated
        stock_service.users_client.get_user_uuid.return_value = None

        stock_service.adjust_stock(7, "decrease", 2)

        stock_service.users_client.get_user_uuid.assert_called_once_with("seller-x")
        stock_service.notifications_client.notify_stock_update.assert_not_called()

    def test_adjust_increase_fires_notification(self, stock_service):
        updated = Stock(product_id=7, quantity=20, updated_at=datetime(2024, 1, 2))
        stock_service.repository.adjust_increase.return_value = updated

        stock_service.adjust_stock(7, "increase", 5)

        stock_service.notifications_client.notify_stock_update.assert_called_once()
        kwargs = stock_service.notifications_client.notify_stock_update.call_args.kwargs
        assert kwargs["current_stock"] == 20

    def test_create_stock_fires_notification(self, stock_service):
        created = Stock(product_id=7, quantity=0, updated_at=datetime(2024, 1, 1))
        stock_service.repository.create.return_value = created

        stock_service.create_stock(7, 0)

        stock_service.notifications_client.notify_stock_update.assert_called_once()
        kwargs = stock_service.notifications_client.notify_stock_update.call_args.kwargs
        assert kwargs["current_stock"] == 0

    def test_failed_adjust_does_not_notify(self, stock_service):
        # Insufficient stock case
        stock_service.repository.adjust_decrease.return_value = None
        stock_service.repository.get_by_product_id.return_value = Stock(
            product_id=7, quantity=2, updated_at=datetime(2024, 1, 2)
        )

        with pytest.raises(ConflictException):
            stock_service.adjust_stock(7, "decrease", 9999)

        stock_service.notifications_client.notify_stock_update.assert_not_called()

    def test_notification_swallows_errors(self, stock_service):
        # If the notifications client itself raises, the stock change still succeeds.
        updated = Stock(product_id=7, quantity=3, updated_at=datetime(2024, 1, 2))
        stock_service.repository.adjust_decrease.return_value = updated
        stock_service.notifications_client.notify_stock_update.side_effect = Exception(
            "boom"
        )

        result = stock_service.adjust_stock(7, "decrease", 2)

        assert result is updated  # adjust_stock still returned the new state

    def test_notification_skipped_when_product_missing(self, stock_service):
        updated = Stock(product_id=99, quantity=3, updated_at=datetime(2024, 1, 2))
        stock_service.repository.adjust_decrease.return_value = updated
        stock_service.product_repository.get_by_id.return_value = None

        stock_service.adjust_stock(99, "decrease", 1)

        stock_service.notifications_client.notify_stock_update.assert_not_called()
