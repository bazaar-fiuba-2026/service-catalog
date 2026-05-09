from psycopg2.extras import RealDictCursor
from src.main.utils.constants import (
    COL_PRODUCT_ID,
    COL_QUANTITY,
    COL_UPDATED_AT,
    STOCK_QUERIES_SUBDIRECTORY,
    QUERY_CREATE_STOCK,
    QUERY_DELETE_STOCK,
    QUERY_GET_STOCK_BY_PRODUCT_ID,
    QUERY_UPDATE_STOCK,
    QUERY_ADJUST_STOCK_INCREASE,
    QUERY_ADJUST_STOCK_DECREASE,
)
from src.main.service.model.Stock import Stock
from src.main.repository.db_utils import get_db_connection, load_query


class StockRepository:
    """Repository for product stock persistence."""

    def _row_to_stock(self, row) -> Stock:
        return Stock(
            product_id=row[COL_PRODUCT_ID],
            quantity=row[COL_QUANTITY],
            updated_at=row[COL_UPDATED_AT],
        )

    def create(self, product_id: int, quantity: int) -> Stock:
        query = load_query(QUERY_CREATE_STOCK, STOCK_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (product_id, quantity))
                row = cur.fetchone()
                conn.commit()
                return self._row_to_stock(row)

    def get_by_product_id(self, product_id: int) -> Stock | None:
        query = load_query(QUERY_GET_STOCK_BY_PRODUCT_ID, STOCK_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (product_id,))
                row = cur.fetchone()
                return self._row_to_stock(row) if row else None

    def update(self, product_id: int, quantity: int) -> Stock | None:
        query = load_query(QUERY_UPDATE_STOCK, STOCK_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (quantity, product_id))
                row = cur.fetchone()
                conn.commit()
                return self._row_to_stock(row) if row else None

    def adjust_increase(self, product_id: int, amount: int) -> Stock | None:
        query = load_query(QUERY_ADJUST_STOCK_INCREASE, STOCK_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (amount, product_id))
                row = cur.fetchone()
                conn.commit()
                return self._row_to_stock(row) if row else None

    def adjust_decrease(self, product_id: int, amount: int) -> Stock | None:
        query = load_query(QUERY_ADJUST_STOCK_DECREASE, STOCK_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (amount, product_id, amount))
                row = cur.fetchone()
                conn.commit()
                return self._row_to_stock(row) if row else None

    def delete_by_product_id(self, product_id: int) -> bool:
        query = load_query(QUERY_DELETE_STOCK, STOCK_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (product_id,))
                deleted = cur.rowcount > 0
                conn.commit()
                return deleted
