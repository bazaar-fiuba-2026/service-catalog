from psycopg2.extras import RealDictCursor
from src.main.utils.constants import (
    CATEGORY_QUERIES_SUBDIRECTORY,
    COL_ID,
    COL_NAME,
    QUERY_COUNT_PRODUCTS_BY_CATEGORY,
    QUERY_CREATE_CATEGORY,
    QUERY_DELETE_CATEGORY_BY_ID,
    QUERY_GET_ALL_CATEGORIES,
    QUERY_GET_CATEGORY_BY_ID,
    QUERY_GET_CATEGORY_BY_NAME,
)
from src.main.service.model.Category import Category
from src.main.repository.db_utils import get_db_connection, load_query


class CategoryRepository:
    """Repository for category persistence."""

    def _row_to_category(self, row) -> Category:
        return Category(id=row[COL_ID], name=row[COL_NAME])

    def get_all(self) -> list[Category]:
        query = load_query(QUERY_GET_ALL_CATEGORIES, CATEGORY_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query)
                return [self._row_to_category(row) for row in cur.fetchall()]

    def get_by_id(self, category_id: int) -> Category | None:
        query = load_query(QUERY_GET_CATEGORY_BY_ID, CATEGORY_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (category_id,))
                row = cur.fetchone()
                return self._row_to_category(row) if row else None

    def get_by_name(self, name: str) -> Category | None:
        query = load_query(QUERY_GET_CATEGORY_BY_NAME, CATEGORY_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (name,))
                row = cur.fetchone()
                return self._row_to_category(row) if row else None

    def create(self, name: str) -> Category:
        query = load_query(QUERY_CREATE_CATEGORY, CATEGORY_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (name,))
                row = cur.fetchone()
                conn.commit()
                return self._row_to_category(row)

    def delete_by_id(self, category_id: int) -> bool:
        query = load_query(QUERY_DELETE_CATEGORY_BY_ID, CATEGORY_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (category_id,))
                deleted = cur.rowcount > 0
                conn.commit()
                return deleted

    def count_products(self, category_id: int) -> int:
        query = load_query(
            QUERY_COUNT_PRODUCTS_BY_CATEGORY, CATEGORY_QUERIES_SUBDIRECTORY
        )
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (category_id,))
                return cur.fetchone()[0]
