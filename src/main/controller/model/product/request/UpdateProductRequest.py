from pydantic import BaseModel, Field, StrictFloat
from pydantic.functional_validators import field_validator
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


class UpdateProductRequest(BaseModel):
    title: str
    description: str
    price: StrictFloat = Field(..., json_schema_extra={"example": 0.01})

    @field_validator("title", mode="before")
    @classmethod
    def validate_title(cls, v):
        if isinstance(v, (bool, int, float)):
            raise BadRequestException("Title must be a str")
        return v

    @field_validator("description", mode="before")
    @classmethod
    def validate_description(cls, v):
        if isinstance(v, (bool, int, float)):
            raise BadRequestException("Description must be a str")
        return v

    @field_validator("price", mode="before")
    @classmethod
    def validate_price(cls, v):
        if isinstance(v, (bool, int, str)):
            raise BadRequestException("Price must be a float (e.g., 234.0)")
        return v
