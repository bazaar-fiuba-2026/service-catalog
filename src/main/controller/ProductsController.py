from fastapi import APIRouter, Depends
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.controller.model.product.response.ProductResponse import ProductResponse
from src.main.controller.model.product.response.ProductDataResponse import (
    ProductDataResponse,
)
from src.main.controller.model.product.response.ProductListDataResponse import (
    ProductListDataResponse,
)
from src.main.service.ProductsService import ProductsService
from src.main.controller.model.product.request.ProductsRequestValidator import (
    validate_create_product,
    validate_update_product,
)

router = APIRouter(prefix="/products", tags=["products"])


def get_products_service() -> ProductsService:
    """Service for product endpoints."""
    return ProductsService()


@router.post("", response_model=ProductDataResponse, status_code=201)
def create_product(
    request: ProductRequest,
    products_service: ProductsService = Depends(get_products_service),
):
    """Create a product."""
    validate_create_product(request)
    product = products_service.create_product(request)
    return ProductDataResponse(data=ProductResponse.from_(product))


@router.get("", response_model=ProductListDataResponse, status_code=200)
def get_all_products(products_service: ProductsService = Depends(get_products_service)):
    """Return all products."""
    products = products_service.get_all_products()
    return ProductListDataResponse(
        data=[ProductResponse.from_(product) for product in products]
    )


@router.get("/{id}", response_model=ProductDataResponse, status_code=200)
def get_product_by_id(
    id: int, products_service: ProductsService = Depends(get_products_service)
):
    """Return a single product."""
    product = products_service.get_product_by_id(id)
    return ProductDataResponse(data=ProductResponse.from_(product))


# todo fixear el swagger
@router.delete("/{id}", response_model=None, status_code=204)
def delete_product(
    id: int, products_service: ProductsService = Depends(get_products_service)
):
    """Delete a product."""
    products_service.delete_product(id)


@router.put("/{id}", response_model=ProductDataResponse, status_code=200)
def update_product(
    id: int,
    request: UpdateProductRequest,
    products_service: ProductsService = Depends(get_products_service),
):
    """UPdate a product."""
    validate_update_product(request)
    product = products_service.update_product(id, request)
    return ProductDataResponse(data=ProductResponse.from_(product))
