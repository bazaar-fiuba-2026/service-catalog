from loguru import logger
from src.main.clients.NotificationsClient import NotificationsClient
from src.main.clients.UsersClient import UsersClient
from src.main.service.model.Stock import Stock
from src.main.repository.ProductRepository import ProductRepository
from src.main.repository.StockRepository import StockRepository
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError
from src.main.errors_middleware.exceptions.ConflictException import ConflictException


class StockService:
    """Service for product stock operations."""

    def __init__(
        self,
        repository: StockRepository = None,
        product_repository: ProductRepository = None,
        notifications_client: NotificationsClient = None,
        users_client: UsersClient = None,
    ):
        self.repository = repository or StockRepository()
        self.product_repository = product_repository or ProductRepository()
        self.notifications_client = notifications_client or NotificationsClient()
        self.users_client = users_client or UsersClient()

    def _notify_stock_update(self, product_id: int, current_stock: int) -> None:
        """Best-effort: ask the product info and ping notifications. Never raises.

        El catalog persiste el seller como username, pero notifications identifica
        usuarios por UUID (asi matchea con los devices registrados desde mobile,
        que usan el `sub` del JWT). Resolvemos username -> UUID antes de
        despachar; si falla la resolucion, salteamos el dispatch porque mandarlo
        con username garantiza delivered=false en notifications.
        """
        try:
            product = self.product_repository.get_by_id(product_id)
            if product is None:
                logger.warning(
                    f"Cannot notify stock-update; product {product_id} not found"
                )
                return

            seller_username = str(product.seller_id)
            seller_uuid = self.users_client.get_user_uuid(seller_username)
            if not seller_uuid:
                logger.warning(
                    f"Cannot resolve seller UUID for username={seller_username}; "
                    f"skipping stock-update notification product_id={product_id}"
                )
                return

            self.notifications_client.notify_stock_update(
                product_id=str(product_id),
                product_title=product.title,
                seller_id=seller_uuid,
                current_stock=current_stock,
            )
        except Exception:
            logger.exception(
                f"Stock-update notification helper failed product_id={product_id}"
            )

    def create_stock(self, product_id: int, quantity: int) -> Stock:
        logger.info(f"Creating stock for product_id={product_id} quantity={quantity}")
        if quantity < 0:
            raise BadRequestException("Stock quantity must be a non-negative integer")
        created = self.repository.create(product_id, quantity)
        # Si el producto arranca con stock por debajo del umbral o en 0, igual avisamos.
        # Notifications decide si dispara o no segun su FSM.
        self._notify_stock_update(product_id, created.quantity)
        return created

    def get_stock(self, product_id: int) -> Stock:
        logger.info(f"Getting stock for product_id={product_id}")
        stock = self.repository.get_by_product_id(product_id)
        if stock is None:
            raise NotFoundError(f"Stock record for product {product_id} not found")
        return stock

    def adjust_stock(self, product_id: int, operation: str, amount: int) -> Stock:
        logger.info(
            f"Adjusting stock product_id={product_id} operation={operation} amount={amount}"
        )
        if operation not in ("increase", "decrease"):
            raise BadRequestException("Operation must be 'increase' or 'decrease'")
        if not isinstance(amount, int) or isinstance(amount, bool) or amount <= 0:
            raise BadRequestException("Amount must be a positive integer")
        if operation == "increase":
            updated = self.repository.adjust_increase(product_id, amount)
            if updated is None:
                raise NotFoundError(f"Stock record for product {product_id} not found")
            self._notify_stock_update(product_id, updated.quantity)
            return updated
        updated = self.repository.adjust_decrease(product_id, amount)
        if updated is not None:
            self._notify_stock_update(product_id, updated.quantity)
            return updated
        if self.repository.get_by_product_id(product_id) is None:
            raise NotFoundError(f"Stock record for product {product_id} not found")
        raise ConflictException("Insufficient stock for this operation")

    def delete_stock(self, product_id: int) -> None:
        logger.info(f"Deleting stock record for product_id={product_id}")
        deleted = self.repository.delete_by_product_id(product_id)
        if not deleted:
            raise NotFoundError(f"Stock record for product {product_id} not found")
