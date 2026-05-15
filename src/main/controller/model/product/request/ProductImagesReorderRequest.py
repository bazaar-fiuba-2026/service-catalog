from pydantic import BaseModel, Field


class ProductImagesReorderRequest(BaseModel):
    """Full ordered list of image ids for the product (gallery order, 0 = cover)."""

    image_ids: list[int] = Field(
        ...,
        description="Every image id for this product, in desired display order",
    )
