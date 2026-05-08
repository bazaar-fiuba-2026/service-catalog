from typing import Optional
from loguru import logger

from src.main.utils.round_helper import round_up_2
from src.main.service.model.Product import Product
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.repository.ProductRepository import ProductRepository
from src.main.repository.CategoryRepository import CategoryRepository
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError
from src.main.utils.constants import DEFAULT_CATEGORY_NAME
from src.main.service.StockService import StockService


class ProductsService:
    """Service for product operations."""

    def __init__(
        self,
        repository: ProductRepository = None,
        category_repository: CategoryRepository = None,
    ):
        self.repository = repository or ProductRepository()
        self.category_repository = category_repository or CategoryRepository()

    def _resolve_category_id(self, category_id: Optional[int]) -> int:
        if category_id is not None:
            category = self.category_repository.get_by_id(category_id)
            if category is None:
                raise BadRequestException(f"Category with id {category_id} not found")
            return category_id
        default = self.category_repository.get_by_name(DEFAULT_CATEGORY_NAME)
        return default.id

    def create_product(self, request: ProductRequest) -> Product:
        logger.info(f"Creating product for seller id={request.seller_id}")
        if request.stock <= 0:
            raise BadRequestException("Stock must be a positive integer")
        category_id = self._resolve_category_id(request.category_id)
        product = Product(
            seller_id=request.seller_id,
            title=request.title,
            description=request.description,
            price=round_up_2(float(request.price)),
            image_url=request.image_url,
            category_id=category_id,
        )
        created = self.repository.create(product)

        stock = StockService().create_stock(created.id, request.stock)
        created.stock = stock.quantity
        return created

    def get_all_products(self) -> list[Product]:
        return self.repository.get_all()

    def get_filtered_products(
        self,
        search: str = None,
        category_id: int = None,
        ids: str = None,
        seller_id: str = None,
        page: int = 1,
        page_size: int = 20,
        in_stock: bool = False,
        sort_by: str = "created_at",
        sort_order: str = "DESC",
        min_price: float = None,
        max_price: float = None,
    ) -> tuple[list[Product], int]:
        return self.repository.get_filtered(
            search=search,
            category_id=category_id,
            ids=ids,
            seller_id=seller_id,
            page=page,
            page_size=page_size,
            in_stock=in_stock,
            sort_by=sort_by,
            sort_order=sort_order,
            min_price=min_price,
            max_price=max_price,
        )

    def get_product_by_id(self, product_id: int) -> Product:
        logger.info(f"Getting product by id={product_id}")
        product = self.repository.get_by_id(product_id)
        if product is None:
            logger.warning(f"Product not found for id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def update_product(self, product_id: int, request: UpdateProductRequest) -> Product:
        logger.info(f"Updating product id={product_id}")
        category_id = None
        if request.category_id is not None:
            category = self.category_repository.get_by_id(request.category_id)
            if category is None:
                raise BadRequestException(
                    f"Category with id {request.category_id} not found"
                )
            category_id = request.category_id
        product = self.repository.update(
            product_id=product_id,
            title=request.title,
            description=request.description,
            price=round_up_2(float(request.price)),
            image_url=request.image_url,
            category_id=category_id,
        )
        if product is None:
            logger.warning(f"Product not found for update id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def update_image(
        self, product_id: int, file_bytes: bytes, filename: str, content_type: str
    ) -> Product:
        logger.info(f"Uploading image for product id={product_id}")
        from src.main.utils.storage_client import upload_image

        product = self.repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError(f"Product with id {product_id} not found")
        image_url = upload_image(file_bytes, filename, content_type)
        updated = self.repository.update_image_url(product_id, image_url)
        return updated

    def enable_product(self, product_id: int, enabled: bool) -> Product:
        logger.info(f"Toggling enabled={enabled} for product id={product_id}")
        product = self.repository.toggle_enabled(product_id, enabled)
        if product is None:
            logger.warning(f"Product not found for toggle id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def delete_product(self, product_id: int) -> None:
        logger.info(f"Deleting product id={product_id}")
        deleted = self.repository.delete_by_id(product_id)
        if not deleted:
            logger.warning(f"Product not found for delete id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
