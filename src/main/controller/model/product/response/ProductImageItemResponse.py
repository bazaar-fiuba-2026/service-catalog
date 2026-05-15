from pydantic import BaseModel

from src.main.service.model.ProductImage import ProductImage


class ProductImageItemResponse(BaseModel):
    id: int
    url: str
    display_order: int

    @staticmethod
    def from_(img: ProductImage) -> "ProductImageItemResponse":
        return ProductImageItemResponse(
            id=img.id, url=img.url, display_order=img.display_order
        )
