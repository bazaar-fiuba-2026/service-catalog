from psycopg2.extras import RealDictCursor
from src.main.utils.constants import (
    COL_CREATED_AT,
    COL_DESCRIPTION,
    COL_ID,
    COL_PRICE,
    COL_SELLER_ID,
    COL_TITLE,
    COL_UPDATED_AT,
    PRODUCT_QUERIES_SUBDIRECTORY,
    QUERY_CREATE_PRODUCT,
    QUERY_DELETE_PRODUCT,
    QUERY_GET_ALL_PRODUCTS,
    QUERY_GET_PRODUCT_BY_ID,
    QUERY_UPDATE_PRODUCT,
)
from src.main.service.model.Product import Product
from src.main.repository.db_utils import get_db_connection, load_query


class ProductRepository:
    """Repository for product persistence."""

    def create(self, product: Product) -> Product:
        """Persist a new product."""
        query = load_query(QUERY_CREATE_PRODUCT, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    query,
                    (
                        product.seller_id,
                        product.title,
                        product.description,
                        product.price,
                    ),
                )
                row = cur.fetchone()
                conn.commit()

                return Product(
                    id=row[COL_ID],
                    seller_id=row[COL_SELLER_ID],
                    title=row[COL_TITLE],
                    description=row[COL_DESCRIPTION],
                    price=float(row[COL_PRICE]),
                    created_at=row[COL_CREATED_AT],
                    updated_at=row[COL_UPDATED_AT],
                )

    def get_all(self) -> list[Product]:
        """Return all products."""
        query = load_query(QUERY_GET_ALL_PRODUCTS, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query)
                rows = cur.fetchall()

                return [
                    Product(
                        id=row[COL_ID],
                        seller_id=row[COL_SELLER_ID],
                        title=row[COL_TITLE],
                        description=row[COL_DESCRIPTION],
                        price=float(row[COL_PRICE]),
                        created_at=row[COL_CREATED_AT],
                        updated_at=row[COL_UPDATED_AT],
                    )
                    for row in rows
                ]

    def get_by_id(self, product_id: int) -> Product | None:
        """Return a product by id."""
        query = load_query(QUERY_GET_PRODUCT_BY_ID, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (product_id,))
                row = cur.fetchone()

                if row is None:
                    return None

                return Product(
                    id=row[COL_ID],
                    seller_id=row[COL_SELLER_ID],
                    title=row[COL_TITLE],
                    description=row[COL_DESCRIPTION],
                    price=float(row[COL_PRICE]),
                    created_at=row[COL_CREATED_AT],
                    updated_at=row[COL_UPDATED_AT],
                )

    def update(
        self, product_id: int, title: str, description: str, price: float
    ) -> Product | None:
        """Update a product."""
        update_query = load_query(QUERY_UPDATE_PRODUCT, PRODUCT_QUERIES_SUBDIRECTORY)
        select_query = load_query(QUERY_GET_PRODUCT_BY_ID, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(update_query, (title, description, price, product_id))
                if cur.rowcount == 0:
                    conn.commit()
                    return None

                conn.commit()

                cur.execute(select_query, (product_id,))
                row = cur.fetchone()

                return Product(
                    id=row[COL_ID],
                    seller_id=row[COL_SELLER_ID],
                    title=row[COL_TITLE],
                    description=row[COL_DESCRIPTION],
                    price=float(row[COL_PRICE]),
                    created_at=row[COL_CREATED_AT],
                    updated_at=row[COL_UPDATED_AT],
                )

    def delete_by_id(self, product_id: int) -> bool:
        """Delete a product by id."""
        query = load_query(QUERY_DELETE_PRODUCT, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (product_id,))
                rows_affected = cur.rowcount
                conn.commit()
                return rows_affected > 0
