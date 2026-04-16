from typing import Union

from pydantic import BaseModel, StrictInt, Field
from pydantic.functional_validators import field_validator
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


class ProductRequest(BaseModel):
    """Request body used to create a product."""

    sellerId: StrictInt
    title: str
    description: str
    price: Union[float, int]

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v):
        if isinstance(v, (bool, int, float)):
            raise BadRequestException("Title must be a string")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v):
        if isinstance(v, (bool, int, float)):
            raise BadRequestException("Description must be a string")
        return v

    @field_validator("sellerId", mode="before")
    @classmethod
    def validate_seller_id(cls, v):
        if isinstance(v, (bool, str, float)):
            raise BadRequestException("Seller id must be an integer")
        return v

    @field_validator("price", mode="before")
    @classmethod
    def validate_price(cls, v):
        if isinstance(v, (bool, str)):
            raise BadRequestException("Price must be a float (e.g., 234.00)")
        return v
