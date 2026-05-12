from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel

from src.main.service.model.ProductAuditLog import ProductAuditLog


class ProductAuditLogResponse(BaseModel):
    id: int
    product_id: int
    changed_by: str
    changed_at: datetime
    previous_value: Optional[dict[str, Any]] = None
    new_value: dict[str, Any]
    reason: Optional[str] = None

    @staticmethod
    def from_(log: ProductAuditLog) -> "ProductAuditLogResponse":
        return ProductAuditLogResponse(
            id=log.id,
            product_id=log.product_id,
            changed_by=log.changed_by,
            changed_at=log.changed_at,
            previous_value=log.previous_value,
            new_value=log.new_value,
            reason=log.reason,
        )
