import os
import psycopg2
from pathlib import Path
from loguru import logger
from src.main.utils.constants import (
    PRODUCT_QUERIES_SUBDIRECTORY,
    QUERY_CREATE_TABLE_PRODUCTS,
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


# todo log
def init_database():
    """Create application tables."""
    logger.info("Opening database connection")
    conn = get_db_connection()
    table_creation_queries = [
        (QUERY_CREATE_TABLE_PRODUCTS, PRODUCT_QUERIES_SUBDIRECTORY),
    ]

    try:
        cur = conn.cursor()
        for filename, subdirectory in table_creation_queries:
            logger.info(f"Executing database init query {filename}")
            query = load_query(filename, subdirectory)
            cur.execute(query)
        conn.commit()
        logger.info("Database initialization finished ok")
    except Exception as e:
        conn.rollback()
        logger.exception("Database initialization failed")
        raise e
    finally:
        cur.close()
        conn.close()
