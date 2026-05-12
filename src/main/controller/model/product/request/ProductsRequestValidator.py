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


def validate_sorting_params(sort_by: str, sort_order: str) -> None:
    """Validation for sorting parameters."""
    valid_sort_fields = {"price", "created_at"}
    valid_sort_orders = {"ASC", "DESC"}

    if sort_by not in valid_sort_fields:
        raise BadRequestException(
            f"Invalid sort_by. Must be one of: {valid_sort_fields}"
        )

    if sort_order not in valid_sort_orders:
        raise BadRequestException(
            f"Invalid sort_order. Must be one of: {valid_sort_orders}"
        )


def validate_price_range(min_price: float | None, max_price: float | None) -> None:
    """Validate optional price range query params."""
    if min_price is not None and max_price is not None and min_price > max_price:
        raise BadRequestException("min_price cannot be greater than max_price")


def parse_recommendations_product_ids(ids: str) -> list[int]:
    """Parse comma-separated product ids for recommendations (at least one required)."""
    if ids is None or not str(ids).strip():
        raise BadRequestException("ids query parameter is required")
    parts = [p.strip() for p in str(ids).split(",") if p.strip()]
    if not parts:
        raise BadRequestException("ids must contain at least one product id")
    out: list[int] = []
    for p in parts:
        try:
            out.append(int(p))
        except ValueError:
            raise BadRequestException(f"Invalid product id: {p}")
    return out
