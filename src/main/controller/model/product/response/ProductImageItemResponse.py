from pydantic import BaseModel

from src.main.service.model.ProductImage import ProductImage


class ProductImageItemResponse(BaseModel):
    id: int
    url: str
    is_primary: bool

    @staticmethod
    def from_(img: ProductImage) -> "ProductImageItemResponse":
        return ProductImageItemResponse(
            id=img.id, url=img.url, is_primary=img.is_primary
        )
