from pydantic import BaseModel
from pydantic.functional_validators import field_validator
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


class StockAdjustRequest(BaseModel):
    operation: str
    amount: int

    @field_validator("operation", mode="before")
    @classmethod
    def validate_operation(cls, v):
        if not isinstance(v, str):
            raise BadRequestException("Operation must be a string")
        return v

    @field_validator("amount", mode="before")
    @classmethod
    def validate_amount(cls, v):
        if isinstance(v, bool) or not isinstance(v, int):
            raise BadRequestException("Amount must be a positive integer")
        return v
