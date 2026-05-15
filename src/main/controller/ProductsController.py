from typing import Optional
from fastapi import APIRouter, Depends, Query, UploadFile, File
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.ToggleSellerEnabledRequest import (
    ToggleSellerEnabledRequest,
)
from src.main.controller.model.product.request.ToggleProductAdminEnabledRequest import (
    ToggleProductAdminEnabledRequest,
)
from src.main.controller.model.product.request.ProductImagesReorderRequest import (
    ProductImagesReorderRequest,
)
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.controller.model.product.response.ProductResponse import ProductResponse
from src.main.controller.model.product.response.ProductDataResponse import (
    ProductDataResponse,
)
from src.main.controller.model.product.response.ProductListDataResponse import (
    PaginationMeta,
    ProductListDataResponse,
)
from src.main.controller.model.product.response.RecommendationsDataResponse import (
    RecommendationsDataResponse,
    RecommendationsResponse,
)
from src.main.controller.model.product.response.OrderByResponse import OrderByResponse
from src.main.controller.model.product.response.ProductAuditLogResponse import (
    ProductAuditLogResponse,
)
from src.main.controller.model.product.response.ProductHistoryDataResponse import (
    ProductHistoryDataResponse,
)
from src.main.controller.model.product.request.ProductsRequestValidator import (
    validate_create_product,
    validate_update_product,
    validate_sorting_params,
    validate_price_range,
    parse_recommendations_product_ids,
)
from src.main.service.ProductsService import ProductsService

router = APIRouter(prefix="/products", tags=["products"])


def get_products_service() -> ProductsService:
    return ProductsService()


@router.post("", response_model=ProductDataResponse, status_code=201)
def create_product(
    request: ProductRequest,
    products_service: ProductsService = Depends(get_products_service),
):
    validate_create_product(request)
    product = products_service.create_product(request)
    return ProductDataResponse(data=ProductResponse.from_(product))


@router.get("", response_model=ProductListDataResponse, status_code=200)
def get_all_products(
    search: Optional[str] = Query(None),
    category_id: Optional[int] = Query(None),
    ids: Optional[str] = Query(None),
    seller_id: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    in_stock: Optional[bool] = Query(None),
    order_by_field: str = Query("created_at"),
    order_by_direction: str = Query("DESC"),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, gt=0),
    catalog_visibility: Optional[bool] = Query(
        None,
        description=(
            "Filter by public catalog visibility (p.enabled AND p.admin_enabled in DB; "
            "`enabled` is the seller flag, exposed as seller_enabled in the API). "
            "Without seller_id: omit or true = only visible in catalog; false = only hidden. "
            "With seller_id: omit = all products for that seller; true/false = filter as above."
        ),
    ),
    products_service: ProductsService = Depends(get_products_service),
):
    validate_sorting_params(order_by_field, order_by_direction)
    validate_price_range(min_price, max_price)

    products, total = products_service.get_filtered_products(
        search=search,
        category_id=category_id,
        ids=ids,
        seller_id=seller_id,
        page=page,
        page_size=page_size,
        in_stock=in_stock if in_stock is not None else True,
        sort_by=order_by_field,
        sort_order=order_by_direction,
        min_price=min_price,
        max_price=max_price,
        catalog_visibility=catalog_visibility,
    )
    return ProductListDataResponse(
        data=[ProductResponse.from_(p) for p in products],
        pagination=PaginationMeta.from_(page, page_size, total),
        order_by=OrderByResponse(field=order_by_field, direction=order_by_direction),
    )


@router.get(
    "/recommendations",
    response_model=RecommendationsDataResponse,
    status_code=200,
)
def get_product_recommendations(
    ids: str = Query(..., description="Comma-separated product IDs (viewed history)"),
    limit: int = Query(10, ge=1, le=50),
    products_service: ProductsService = Depends(get_products_service),
):
    product_ids = parse_recommendations_product_ids(ids)
    products = products_service.get_recommendations_by_category(product_ids, limit)
    return RecommendationsDataResponse(
        data=RecommendationsResponse(
            recommendations=[ProductResponse.from_(p) for p in products],
        )
    )


@router.get("/{id}/history", response_model=ProductHistoryDataResponse, status_code=200)
def get_product_history(
    id: int, products_service: ProductsService = Depends(get_products_service)
):
    entries = products_service.get_product_audit_history(id)
    return ProductHistoryDataResponse(
        data=[ProductAuditLogResponse.from_(e) for e in entries]
    )


@router.get("/{id}", response_model=ProductDataResponse, status_code=200)
def get_product_by_id(
    id: int, products_service: ProductsService = Depends(get_products_service)
):
    product = products_service.get_product_by_id(id)
    return ProductDataResponse(data=ProductResponse.from_(product))


@router.patch(
    "/{id}/images/reorder", response_model=ProductDataResponse, status_code=200
)
def reorder_product_images(
    id: int,
    request: ProductImagesReorderRequest,
    products_service: ProductsService = Depends(get_products_service),
):
    product = products_service.reorder_product_images(id, request.image_ids)
    return ProductDataResponse(data=ProductResponse.from_(product))


@router.delete("/{id}/images/{image_id}", status_code=204)
def delete_product_image(
    id: int,
    image_id: int,
    products_service: ProductsService = Depends(get_products_service),
):
    products_service.delete_product_image(id, image_id)


@router.delete("/{id}", response_model=None, status_code=204)
def delete_product(
    id: int, products_service: ProductsService = Depends(get_products_service)
):
    products_service.delete_product(id)


@router.put("/{id}", response_model=ProductDataResponse, status_code=200)
def update_product(
    id: int,
    request: UpdateProductRequest,
    products_service: ProductsService = Depends(get_products_service),
):
    validate_update_product(request)
    product = products_service.update_product(id, request)
    return ProductDataResponse(data=ProductResponse.from_(product))


@router.patch("/{id}/image", response_model=ProductDataResponse, status_code=200)
def update_product_images(
    id: int,
    files: list[UploadFile] = File(...),
    products_service: ProductsService = Depends(get_products_service),
):
    uploads: list[tuple[bytes, str, str | None]] = []
    for idx, file in enumerate(files):
        raw_name = file.filename or f"image_{idx}"
        uploads.append(
            (
                file.file.read(),
                raw_name,
                file.content_type,
            )
        )
    product = products_service.upload_product_images(id, uploads)
    return ProductDataResponse(data=ProductResponse.from_(product))


@router.patch(
    "/{id}/seller-enabled", response_model=ProductDataResponse, status_code=200
)
def set_product_seller_enabled(
    id: int,
    request: ToggleSellerEnabledRequest,
    products_service: ProductsService = Depends(get_products_service),
):
    product = products_service.set_product_seller_enabled(
        id,
        request.seller_enabled,
        request.changed_by,
        request.reason,
    )
    return ProductDataResponse(data=ProductResponse.from_(product))


@router.patch(
    "/{id}/admin-enabled", response_model=ProductDataResponse, status_code=200
)
def set_product_admin_enabled(
    id: int,
    request: ToggleProductAdminEnabledRequest,
    products_service: ProductsService = Depends(get_products_service),
):
    product = products_service.set_product_admin_enabled(
        id,
        request.admin_enabled,
        request.changed_by,
        request.reason,
    )
    return ProductDataResponse(data=ProductResponse.from_(product))
