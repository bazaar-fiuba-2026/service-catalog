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
from src.main.utils.constants import DEFAULT_CATEGORY_NAME, MAX_PRODUCT_IMAGES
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
        catalog_visibility: bool | None = None,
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
            catalog_visibility=catalog_visibility,
        )

    def get_recommendations_by_category(
        self, product_ids: list[int], limit: int
    ) -> list[Product]:
        return self.repository.get_recommendations_by_category(product_ids, limit)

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
            category_id=category_id,
        )
        if product is None:
            logger.warning(f"Product not found for update id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def upload_product_images(
        self, product_id: int, uploads: list[tuple[bytes, str, str | None]]
    ) -> Product:
        """Upload image files to storage and append rows; first file is primary if none exist."""
        from src.main.utils.storage_client import upload_image

        if not uploads:
            raise BadRequestException("At least one image file is required")

        logger.info(
            f"Uploading {len(uploads)} image file(s) for product id={product_id}"
        )
        product = self.repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError(f"Product with id {product_id} not found")

        current = self.repository.count_images(product_id)
        if current + len(uploads) > MAX_PRODUCT_IMAGES:
            raise BadRequestException(
                f"A product cannot have more than {MAX_PRODUCT_IMAGES} images"
            )

        pairs: list[tuple[str, bool]] = []
        for i, (file_bytes, filename, content_type) in enumerate(uploads):
            safe_name = f"{product_id}_{filename}"
            ct = content_type or "application/octet-stream"
            url = upload_image(file_bytes, safe_name, ct)
            is_primary = current == 0 and i == 0
            pairs.append((url, is_primary))

        self.repository.append_product_images(product_id, pairs)
        updated = self.repository.get_by_id(product_id)
        return updated

    def delete_product_image(self, product_id: int, image_id: int) -> None:
        logger.info(f"Deleting image id={image_id} for product id={product_id}")
        product = self.repository.get_by_id(product_id)
        if product is None:
            raise NotFoundError(f"Product with id {product_id} not found")
        match = next((im for im in product.images if im.id == image_id), None)
        if match is None:
            raise NotFoundError(
                f"Image with id {image_id} not found for product {product_id}"
            )
        if match.is_primary:
            raise BadRequestException("The primary product image cannot be deleted")
        deleted = self.repository.delete_non_primary_image(product_id, image_id)
        if not deleted:
            raise NotFoundError(
                f"Image with id {image_id} not found for product {product_id}"
            )

    def set_product_seller_enabled(
        self, product_id: int, seller_enabled: bool
    ) -> Product:
        logger.info(
            f"Toggling seller_enabled={seller_enabled} for product id={product_id}"
        )
        existing = self.repository.get_by_id(product_id)
        if existing is None:
            logger.warning(f"Product not found for toggle id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        if seller_enabled and not existing.admin_enabled:
            raise BadRequestException(
                "Product was disabled by an administrator and cannot be re-enabled by the seller"
            )
        product = self.repository.toggle_seller_enabled(product_id, seller_enabled)
        if product is None:
            logger.warning(f"Product not found for toggle id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def set_product_admin_enabled(
        self, product_id: int, admin_enabled: bool
    ) -> Product:
        logger.info(
            f"Toggling admin_enabled={admin_enabled} for product id={product_id}"
        )
        product = self.repository.toggle_admin_enabled(product_id, admin_enabled)
        if product is None:
            logger.warning(f"Product not found for admin toggle id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
        return product

    def delete_product(self, product_id: int) -> None:
        logger.info(f"Deleting product id={product_id}")
        deleted = self.repository.delete_by_id(product_id)
        if not deleted:
            logger.warning(f"Product not found for delete id={product_id}")
            raise NotFoundError(f"Product with id {product_id} not found")
