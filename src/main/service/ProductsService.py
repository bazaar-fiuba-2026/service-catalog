from loguru import logger

from src.main.utils.round_helper import round_up_2
from src.main.service.model.Product import Product
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.repository.ProductRepository import ProductRepository
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError


class ProductsService:
    """Service for product operations."""

    def __init__(self, repository: ProductRepository = None):
        self.repository = repository or ProductRepository()

    def create_product(self, request: ProductRequest) -> Product:
        """Create a product"""
        logger.info(f"Creating product for seller id={request.sellerId}")
        product = Product(
            seller_id=request.sellerId,
            title=request.title,
            description=request.description,
            price=round_up_2(float(request.price)),
        )

        return self.repository.create(product)

    def get_all_products(self) -> list[Product]:
        """Return all products"""
        return self.repository.get_all()

    def get_product_by_id(self, product_id: int) -> Product:
        """Return a product by id."""
        logger.info(f"Getting product by id={product_id}")
        product = self.repository.get_by_id(product_id)
        if product is None:
            logger.warning(f"Product not found for id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def update_product(self, product_id: int, request: UpdateProductRequest) -> Product:
        """Update a product."""
        logger.info(f"Updating product id={product_id}")
        product = self.repository.update(
            product_id=product_id,
            title=request.title,
            description=request.description,
            price=round_up_2(float(request.price)),
        )
        if product is None:
            logger.warning(f"Product not found for update id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def delete_product(self, product_id: int) -> None:
        """Delete a product by id."""
        logger.info(f"Deleting product id={product_id}")
        deleted = self.repository.delete_by_id(product_id)
        if not deleted:
            logger.warning(f"Product not found for delete id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
