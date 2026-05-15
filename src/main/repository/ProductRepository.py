import json
from psycopg2.extras import RealDictCursor, execute_values
from src.main.utils.constants import (
    COL_ADMIN_ENABLED,
    COL_CATEGORY_ID,
    COL_CATEGORY_NAME,
    COL_CREATED_AT,
    COL_DESCRIPTION,
    COL_ENABLED,
    COL_ID,
    COL_IMAGES,
    COL_PRICE,
    COL_QUANTITY,
    COL_SELLER_ID,
    COL_TITLE,
    COL_UPDATED_AT,
    PRODUCT_QUERIES_SUBDIRECTORY,
    QUERY_CREATE_PRODUCT,
    QUERY_COUNT_PRODUCT_IMAGES,
    QUERY_DELETE_PRODUCT,
    QUERY_DELETE_PRODUCT_IMAGE,
    QUERY_FILTER_BY_CATALOG_VISIBLE,
    QUERY_FILTER_BY_NOT_CATALOG_VISIBLE,
    QUERY_FILTER_BY_SELLER,
    QUERY_GET_ALL_PRODUCTS,
    QUERY_GET_PRODUCT_BY_ID,
    QUERY_GET_RECOMMENDATIONS_BY_CATEGORY,
    QUERY_COUNT_PRODUCTS_FILTERED_BASE,
    QUERY_GET_PRODUCTS_FILTERED_BASE,
    QUERY_FILTER_BY_IDS,
    QUERY_FILTER_BY_SEARCH,
    QUERY_FILTER_BY_MIN_PRICE,
    QUERY_FILTER_BY_MAX_PRICE,
    QUERY_FILTER_BY_CATEGORY,
    QUERY_FILTER_IN_STOCK,
    QUERY_LIMIT_RESULTS,
    QUERY_OFFSET_RESULTS,
    QUERY_TOGGLE_PRODUCT_ENABLED_TRUE,
    QUERY_TOGGLE_PRODUCT_ENABLED_FALSE,
    QUERY_TOGGLE_PRODUCT_ADMIN_ENABLED,
    QUERY_UPDATE_PRODUCT,
    QUERY_INSERT_PRODUCT_IMAGE,
    QUERY_MAX_DISPLAY_ORDER,
    QUERY_RENUMBER_PRODUCT_IMAGES,
    QUERY_BUMP_PRODUCT_IMAGES_DISPLAY_ORDER,
)
from src.main.service.model.Product import Product
from src.main.service.model.ProductImage import ProductImage
from src.main.repository.db_utils import get_db_connection, load_query

_DISPLAY_ORDER_REORDER_BUMP = 1_000_000


def _parse_row_images(row) -> list[ProductImage]:
    raw = row.get(COL_IMAGES)
    if raw is None:
        return []
    if isinstance(raw, bytes):
        raw = json.loads(raw.decode())
    elif isinstance(raw, str):
        raw = json.loads(raw)
    if not raw:
        return []
    return [
        ProductImage(
            id=int(item["id"]),
            url=str(item["url"]),
            display_order=int(item["display_order"]),
        )
        for item in raw
    ]


class ProductRepository:
    """Repository for product persistence."""

    def _row_to_product(self, row) -> Product:
        return Product(
            id=row[COL_ID],
            seller_id=row[COL_SELLER_ID],
            title=row[COL_TITLE],
            description=row[COL_DESCRIPTION],
            price=float(row[COL_PRICE]),
            images=_parse_row_images(row),
            category_id=row.get(COL_CATEGORY_ID),
            category_name=row.get(COL_CATEGORY_NAME),
            stock=row.get(COL_QUANTITY),
            seller_enabled=row.get(COL_ENABLED, True),
            admin_enabled=row.get(COL_ADMIN_ENABLED, True),
            created_at=row[COL_CREATED_AT],
            updated_at=row[COL_UPDATED_AT],
        )

    def create(self, product: Product) -> Product:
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
                        product.category_id,
                    ),
                )
                row = cur.fetchone()
                product_id = row[COL_ID]
                conn.commit()
                return self.get_by_id(product_id)

    def count_images(self, product_id: int) -> int:
        q = load_query(QUERY_COUNT_PRODUCT_IMAGES, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(q, (product_id,))
                row = cur.fetchone()
                return int(row["cnt"]) if row else 0

    def max_display_order(self, product_id: int) -> int:
        q = load_query(QUERY_MAX_DISPLAY_ORDER, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(q, (product_id,))
                row = cur.fetchone()
                return int(row["m"]) if row else -1

    def append_product_images(
        self, product_id: int, items: list[tuple[str, int]]
    ) -> list[ProductImage]:
        insert_q = load_query(QUERY_INSERT_PRODUCT_IMAGE, PRODUCT_QUERIES_SUBDIRECTORY)
        out: list[ProductImage] = []
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                for url, display_order in items:
                    cur.execute(insert_q, (product_id, url, display_order))
                    r = cur.fetchone()
                    out.append(
                        ProductImage(
                            id=int(r["id"]),
                            url=str(r["url"]),
                            display_order=int(r["display_order"]),
                        )
                    )
                conn.commit()
        return out

    def delete_product_image_and_renumber(self, product_id: int, image_id: int) -> bool:
        del_q = load_query(QUERY_DELETE_PRODUCT_IMAGE, PRODUCT_QUERIES_SUBDIRECTORY)
        renum_q = load_query(
            QUERY_RENUMBER_PRODUCT_IMAGES, PRODUCT_QUERIES_SUBDIRECTORY
        )
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(del_q, (image_id, product_id))
                if cur.fetchone() is None:
                    conn.rollback()
                    return False
                cur.execute(renum_q, (product_id,))
                conn.commit()
        return True

    def reorder_product_images(self, product_id: int, image_ids: list[int]) -> None:
        """Set display_order from the given full order (0 .. n-1) in one statement."""
        rows = [(img_id, pos, product_id) for pos, img_id in enumerate(image_ids)]
        bump_q = load_query(
            QUERY_BUMP_PRODUCT_IMAGES_DISPLAY_ORDER, PRODUCT_QUERIES_SUBDIRECTORY
        )
        sql = """
            UPDATE product_images AS pi
            SET display_order = v.display_order::int
            FROM (VALUES %s) AS v(image_id, display_order, product_id)
            WHERE pi.id = v.image_id AND pi.product_id = v.product_id
        """
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    bump_q,
                    (_DISPLAY_ORDER_REORDER_BUMP, product_id),
                )
                execute_values(
                    cur,
                    sql,
                    rows,
                    template="(%s::int, %s::int, %s::int)",
                )
                conn.commit()

    def get_all(self) -> list[Product]:
        query = load_query(QUERY_GET_ALL_PRODUCTS, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query)
                return [self._row_to_product(row) for row in cur.fetchall()]

    def get_filtered(
        self,
        search: str = None,
        category_id: int = None,
        ids: str = None,
        seller_id: str = None,
        page: int = 1,
        page_size: int = 20,
        in_stock: bool = False,
        sort_by: str = "created_at",
        sort_order: str = "DESC",
        min_price: float = None,
        max_price: float = None,
        catalog_visibility: bool | None = None,
    ) -> tuple[list[Product], int]:
        def fragment(name):
            return load_query(name, PRODUCT_QUERIES_SUBDIRECTORY).strip()

        data_base = load_query(
            QUERY_GET_PRODUCTS_FILTERED_BASE, PRODUCT_QUERIES_SUBDIRECTORY
        )
        count_base = load_query(
            QUERY_COUNT_PRODUCTS_FILTERED_BASE, PRODUCT_QUERIES_SUBDIRECTORY
        )
        conditions = []
        params = []

        if seller_id is None:
            if catalog_visibility is False:
                conditions.append(fragment(QUERY_FILTER_BY_NOT_CATALOG_VISIBLE))
            else:
                conditions.append(fragment(QUERY_FILTER_BY_CATALOG_VISIBLE))
        else:
            if catalog_visibility is True:
                conditions.append(fragment(QUERY_FILTER_BY_CATALOG_VISIBLE))
            elif catalog_visibility is False:
                conditions.append(fragment(QUERY_FILTER_BY_NOT_CATALOG_VISIBLE))

        if seller_id is not None:
            conditions.append(fragment(QUERY_FILTER_BY_SELLER))
            params.append(seller_id)

        if ids is not None:
            id_list = [int(i.strip()) for i in ids.split(",") if i.strip()]
            conditions.append(fragment(QUERY_FILTER_BY_IDS))
            params.append(id_list)
        else:
            if search:
                conditions.append(fragment(QUERY_FILTER_BY_SEARCH))
                term = f"%{search}%"
                params.extend([term, term])
            if category_id is not None:
                conditions.append(fragment(QUERY_FILTER_BY_CATEGORY))
                params.append(category_id)
            if min_price is not None:
                conditions.append(fragment(QUERY_FILTER_BY_MIN_PRICE))
                params.append(min_price)
            if max_price is not None:
                conditions.append(fragment(QUERY_FILTER_BY_MAX_PRICE))
                params.append(max_price)
            if in_stock:
                conditions.append(fragment(QUERY_FILTER_IN_STOCK))

        where_clause = ""
        if conditions:
            where_clause = " WHERE " + " AND ".join(conditions)

        count_query = count_base + where_clause
        offset = (page - 1) * page_size

        order_by_clause = f"ORDER BY p.{sort_by} {sort_order}"

        data_query = (
            data_base
            + where_clause
            + " "
            + order_by_clause
            + " "
            + fragment(QUERY_LIMIT_RESULTS)
            + " "
            + fragment(QUERY_OFFSET_RESULTS)
        )
        data_params = params + [page_size, offset]

        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(count_query, params)
                total = cur.fetchone()[0]
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(data_query, data_params)
                products = [self._row_to_product(row) for row in cur.fetchall()]

        return products, total

    def get_recommendations_by_category(
        self, seed_product_ids: list[int], limit: int
    ) -> list[Product]:
        """Products in the same categories as seed ids, catalog-visible (input ids may appear)."""
        query = load_query(
            QUERY_GET_RECOMMENDATIONS_BY_CATEGORY, PRODUCT_QUERIES_SUBDIRECTORY
        )
        params = (seed_product_ids, limit)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, params)
                return [self._row_to_product(row) for row in cur.fetchall()]

    def get_by_id(self, product_id: int) -> Product | None:
        query = load_query(QUERY_GET_PRODUCT_BY_ID, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(query, (product_id,))
                row = cur.fetchone()
                return self._row_to_product(row) if row else None

    def update(
        self,
        product_id: int,
        title: str,
        description: str,
        price: float,
        category_id: int = None,
    ) -> Product | None:
        update_query = load_query(QUERY_UPDATE_PRODUCT, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(
                    update_query,
                    (title, description, price, category_id, product_id),
                )
                if cur.rowcount == 0:
                    conn.commit()
                    return None
                conn.commit()

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                select_query = load_query(
                    QUERY_GET_PRODUCT_BY_ID, PRODUCT_QUERIES_SUBDIRECTORY
                )
                cur.execute(select_query, (product_id,))
                row = cur.fetchone()
                return self._row_to_product(row) if row else None

    def toggle_seller_enabled(
        self, product_id: int, seller_enabled: bool
    ) -> Product | None:
        if seller_enabled:
            toggle_query = load_query(
                QUERY_TOGGLE_PRODUCT_ENABLED_TRUE, PRODUCT_QUERIES_SUBDIRECTORY
            )
            toggle_params = (product_id,)
        else:
            toggle_query = load_query(
                QUERY_TOGGLE_PRODUCT_ENABLED_FALSE, PRODUCT_QUERIES_SUBDIRECTORY
            )
            toggle_params = (product_id,)
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(toggle_query, toggle_params)
                if cur.rowcount == 0:
                    conn.commit()
                    return None
                conn.commit()

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                select_query = load_query(
                    QUERY_GET_PRODUCT_BY_ID, PRODUCT_QUERIES_SUBDIRECTORY
                )
                cur.execute(select_query, (product_id,))
                row = cur.fetchone()
                return self._row_to_product(row) if row else None

    def toggle_admin_enabled(
        self, product_id: int, admin_enabled: bool
    ) -> Product | None:
        toggle_query = load_query(
            QUERY_TOGGLE_PRODUCT_ADMIN_ENABLED, PRODUCT_QUERIES_SUBDIRECTORY
        )
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(toggle_query, (admin_enabled, product_id))
                if cur.rowcount == 0:
                    conn.commit()
                    return None
                conn.commit()

            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                select_query = load_query(
                    QUERY_GET_PRODUCT_BY_ID, PRODUCT_QUERIES_SUBDIRECTORY
                )
                cur.execute(select_query, (product_id,))
                row = cur.fetchone()
                return self._row_to_product(row) if row else None

    def delete_by_id(self, product_id: int) -> bool:
        query = load_query(QUERY_DELETE_PRODUCT, PRODUCT_QUERIES_SUBDIRECTORY)
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(query, (product_id,))
                rows_affected = cur.rowcount
                conn.commit()
                return rows_affected > 0
