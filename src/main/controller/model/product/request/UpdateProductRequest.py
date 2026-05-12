from typing import Optional, Union

from pydantic import BaseModel, Field
from pydantic.functional_validators import field_validator
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


class UpdateProductRequest(BaseModel):
    title: str
    description: str
    price: Union[float, int] = Field(..., json_schema_extra={"example": 0.01})
    category_id: Optional[int] = None
    changed_by: str
    reason: Optional[str] = None

    @field_validator("changed_by", mode="before")
    @classmethod
    def validate_changed_by(cls, v):
        if isinstance(v, (bool, int, float)):
            raise BadRequestException("changed_by must be a string")
        if v is None or not str(v).strip():
            raise BadRequestException("changed_by must be a non-empty string")
        return str(v).strip()

    @field_validator("reason", mode="before")
    @classmethod
    def normalize_reason(cls, v):
        if v is None:
            return None
        if isinstance(v, (bool, int, float)):
            raise BadRequestException("reason must be a string or null")
        s = str(v).strip()
        return s if s else None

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
        if isinstance(v, (bool, str)):
            raise BadRequestException("Price must be a float (e.g., 234.0)")
        return v
