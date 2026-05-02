from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


def validate_create_product(request: ProductRequest) -> None:
    """Validation  to create a product."""
    if request.price <= 0:
        raise BadRequestException("Price must be greater than 0")

    if not request.title or not request.title.strip():
        raise BadRequestException("Title can not be empty")

    if not request.seller_id or not request.seller_id.strip():
        raise BadRequestException("Seller id can not be empty")

    if not request.description or not request.description.strip():
        raise BadRequestException("Description can not be empty")


def validate_update_product(request: UpdateProductRequest) -> None:
    """Validation to update a product."""
    if request.price <= 0:
        raise BadRequestException("Price must be greater than 0")

    if not request.title or not request.title.strip():
        raise BadRequestException("Title can not be empty")

    if not request.description or not request.description.strip():
        raise BadRequestException("Description can not be empty")
