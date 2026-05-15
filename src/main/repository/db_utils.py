import os
import psycopg2
from pathlib import Path
from loguru import logger
from src.main.utils.constants import (
    CATEGORY_QUERIES_SUBDIRECTORY,
    PRODUCT_QUERIES_SUBDIRECTORY,
    QUERY_CREATE_TABLE_CATEGORIES,
    QUERY_CREATE_TABLE_PRODUCTS,
    QUERY_CREATE_TABLE_PRODUCT_IMAGES,
    QUERY_MIGRATE_PRODUCT_IMAGES_DISPLAY_ORDER,
    QUERY_MIGRATE_LEGACY_IMAGE_URL_TO_PRODUCT_IMAGES,
    QUERY_CREATE_TABLE_PRODUCT_AUDIT_LOG,
    STOCK_QUERIES_SUBDIRECTORY,
    QUERY_CREATE_TABLE_STOCK,
    DEFAULT_CATEGORY_NAME,
)


def get_db_connection():
    """Create a database connection."""
    return psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        port=os.getenv("DATABASE_PORT"),
        database=os.getenv("DATABASE_NAME"),
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
    )


def get_queries_dir(subdirectory: str) -> Path:
    return Path(__file__).parent / "queries" / subdirectory


def load_query(filename: str, subdirectory: str) -> str:
    query_path = get_queries_dir(subdirectory) / filename
    with open(query_path, "r") as f:
        return f.read()


def init_database():
    """Create application tables and run migrations."""
    logger.info("Opening database connection")
    conn = get_db_connection()
    try:
        cur = conn.cursor()

        logger.info("Enabling unaccent extension")
        cur.execute("CREATE EXTENSION IF NOT EXISTS unaccent")

        logger.info("Creating categories table")
        cur.execute(
            load_query(QUERY_CREATE_TABLE_CATEGORIES, CATEGORY_QUERIES_SUBDIRECTORY)
        )

        logger.info("Seeding default category")
        cur.execute(
            "INSERT INTO categories (name) VALUES (%s) ON CONFLICT (name) DO NOTHING",
            (DEFAULT_CATEGORY_NAME,),
        )

        logger.info("Creating products table")
        cur.execute(
            load_query(QUERY_CREATE_TABLE_PRODUCTS, PRODUCT_QUERIES_SUBDIRECTORY)
        )

        logger.info("Migrating products columns (image_url, category_id)")
        cur.execute(
            "ALTER TABLE products ADD COLUMN IF NOT EXISTS image_url VARCHAR(500)"
        )
        cur.execute(
            "ALTER TABLE products ADD COLUMN IF NOT EXISTS category_id INTEGER REFERENCES categories(id)"
        )
        cur.execute(
            "UPDATE products SET category_id = (SELECT id FROM categories WHERE name = %s) WHERE category_id IS NULL",
            (DEFAULT_CATEGORY_NAME,),
        )
        cur.execute("ALTER TABLE products ALTER COLUMN category_id SET NOT NULL")

        logger.info("Creating product_images table")
        cur.execute(
            load_query(QUERY_CREATE_TABLE_PRODUCT_IMAGES, PRODUCT_QUERIES_SUBDIRECTORY)
        )
        cur.execute(
            load_query(
                QUERY_MIGRATE_PRODUCT_IMAGES_DISPLAY_ORDER,
                PRODUCT_QUERIES_SUBDIRECTORY,
            )
        )
        cur.execute(
            load_query(
                QUERY_MIGRATE_LEGACY_IMAGE_URL_TO_PRODUCT_IMAGES,
                PRODUCT_QUERIES_SUBDIRECTORY,
            )
        )

        logger.info("Migrating products columns (enabled)")
        cur.execute(
            "ALTER TABLE products ADD COLUMN IF NOT EXISTS enabled BOOLEAN NOT NULL DEFAULT TRUE"
        )

        logger.info("Migrating products columns (admin_enabled)")
        cur.execute(
            "ALTER TABLE products ADD COLUMN IF NOT EXISTS admin_enabled BOOLEAN NOT NULL DEFAULT TRUE"
        )

        logger.info("Creating product_stock table")
        cur.execute(load_query(QUERY_CREATE_TABLE_STOCK, STOCK_QUERIES_SUBDIRECTORY))

        logger.info("Creating product_audit_log table")
        cur.execute(
            load_query(
                QUERY_CREATE_TABLE_PRODUCT_AUDIT_LOG, PRODUCT_QUERIES_SUBDIRECTORY
            )
        )

        conn.commit()
        logger.info("Database initialization finished ok")
    except Exception as e:
        conn.rollback()
        logger.exception("Database initialization failed")
        raise e
    finally:
        cur.close()
        conn.close()
