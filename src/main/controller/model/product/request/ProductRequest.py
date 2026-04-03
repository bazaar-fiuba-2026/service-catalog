from pydantic import BaseModel


class ProductRequest(BaseModel):
    """Request body used to create a product."""

    sellerId: int
    title: str
    description: str
    price: float
