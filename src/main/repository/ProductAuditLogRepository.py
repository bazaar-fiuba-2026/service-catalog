import json
from typing import Any, Optional

from psycopg2.extras import Json, RealDictCursor

from src.main.repository.db_utils import get_db_connection, load_query
from src.main.service.model.ProductAuditLog import ProductAuditLog
from src.main.utils.constants import (
    PRODUCT_QUERIES_SUBDIRECTORY,
    QUERY_GET_PRODUCT_AUDIT_LOG_BY_PRODUCT_ID,
    QUERY_INSERT_PRODUCT_AUDIT_LOG,
)


def _json_obj(value) -> Optional[dict[str, Any]]:
    if value is None:
        return None
    if isinstance(value, dict):
        return value
    if isinstance(value, str):
        return json.loads(value)
    if isinstance(value, bytes):
        return json.loads(value.decode())
    return dict(value)


class ProductAuditLogRepository:
    """Persistence for product_audit_log."""

    def insert(
        self,
        product_id: int,
        changed_by: str,
        previous_value: Optional[dict[str, Any]],
        new_value: dict[str, Any],
        reason: Optional[str],
    ) -> ProductAuditLog:
        query = load_query(QUERY_INSERT_PRODUCT_AUDIT_LOG, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    query,
                    (
                        product_id,
                        changed_by,
                        Json(previous_value) if previous_value is not None else None,
                        Json(new_value),
                        reason,
                    ),
                )
                row = cur.fetchone()
                conn.commit()
        return self._row_to_model(row)

    def list_by_product_id(self, product_id: int) -> list[ProductAuditLog]:
        query = load_query(
            QUERY_GET_PRODUCT_AUDIT_LOG_BY_PRODUCT_ID, PRODUCT_QUERIES_SUBDIRECTORY
        )
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (product_id,))
                rows = cur.fetchall()
        return [self._row_to_model(r) for r in rows]

    def _row_to_model(self, row) -> ProductAuditLog:
        return ProductAuditLog(
            id=int(row["id"]),
            product_id=int(row["product_id"]),
            changed_by=str(row["changed_by"]),
            changed_at=row["changed_at"],
            previous_value=_json_obj(row.get("previous_value")),
            new_value=_json_obj(row["new_value"]) or {},
            reason=row.get("reason"),
        )
