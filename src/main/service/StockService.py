from loguru import logger
from src.main.service.model.Stock import Stock
from src.main.repository.StockRepository import StockRepository
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError
from src.main.errors_middleware.exceptions.ConflictException import ConflictException


class StockService:
    """Service for product stock operations."""

    def __init__(self, repository: StockRepository = None):
        self.repository = repository or StockRepository()

    def create_stock(self, product_id: int, quantity: int) -> Stock:
        logger.info(f"Creating stock for product_id={product_id} quantity={quantity}")
        if quantity < 0:
            raise BadRequestException("Stock quantity must be a non-negative integer")
        return self.repository.create(product_id, quantity)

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
            return updated
        updated = self.repository.adjust_decrease(product_id, amount)
        if updated is not None:
            return updated
        if self.repository.get_by_product_id(product_id) is None:
            raise NotFoundError(f"Stock record for product {product_id} not found")
        raise ConflictException("Insufficient stock for this operation")

    def delete_stock(self, product_id: int) -> None:
        logger.info(f"Deleting stock record for product_id={product_id}")
        deleted = self.repository.delete_by_product_id(product_id)
        if not deleted:
            raise NotFoundError(f"Stock record for product {product_id} not found")
