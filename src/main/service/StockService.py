from loguru import logger
from src.main.service.model.Stock import Stock
from src.main.repository.StockRepository import StockRepository
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError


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
        stock = self.repository.get_by_product_id(product_id)
        if stock is None:
            raise NotFoundError(f"Stock record for product {product_id} not found")
        if operation == "increase":
            new_quantity = stock.quantity + amount
        else:
            new_quantity = stock.quantity - amount
            if new_quantity < 0:
                raise BadRequestException(
                    f"Cannot decrease stock by {amount}: current quantity is {stock.quantity}"
                )
        updated = self.repository.update(product_id, new_quantity)
        return updated

    def delete_stock(self, product_id: int) -> None:
        logger.info(f"Deleting stock record for product_id={product_id}")
        deleted = self.repository.delete_by_product_id(product_id)
        if not deleted:
            raise NotFoundError(f"Stock record for product {product_id} not found")
