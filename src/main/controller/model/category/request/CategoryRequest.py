from pydantic import BaseModel
from pydantic.functional_validators import field_validator
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


class CategoryRequest(BaseModel):
    name: str

    @field_validator("name", mode="before")
    @classmethod
    def validate_name(cls, v):
        if isinstance(v, (bool, int, float)):
            raise BadRequestException("Category name must be a string")
        return v
