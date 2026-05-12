from typing import Optional

from pydantic import BaseModel
from pydantic.functional_validators import field_validator
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


class ToggleProductAdminEnabledRequest(BaseModel):
    admin_enabled: bool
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
