from datetime import datetime
from typing import Any, Optional


class ProductAuditLog:
    """Domain model for a single product change audit row."""

    def __init__(
        self,
        id: int,
        product_id: int,
        changed_by: str,
        changed_at: datetime,
        new_value: dict[str, Any],
        previous_value: Optional[dict[str, Any]] = None,
        reason: Optional[str] = None,
    ):
        self.id = id
        self.product_id = product_id
        self.changed_by = changed_by
        self.changed_at = changed_at
        self.previous_value = previous_value
        self.new_value = new_value
        self.reason = reason
