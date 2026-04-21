import os
import psycopg2
import pytest
from fastapi.testclient import TestClient
from src.main.repository.db_utils import init_database
from src.main.utils.constants import DEFAULT_CATEGORY_NAME

TEST_DATABASE_NAME = "sandbox"


def create_test_database_if_needed() -> None:
    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        port=os.getenv("DATABASE_PORT"),
        database="postgres",
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
    )
    conn.autocommit = True

    try:
        with conn.cursor() as cur:  # todo pasar tamb a un archivo con la query
            cur.execute(
                "SELECT 1 FROM pg_database WHERE datname = %s",
                (TEST_DATABASE_NAME,),
            )
            exists = cur.fetchone() is not None

            if not exists:
                cur.execute(f"CREATE DATABASE {TEST_DATABASE_NAME}")
    finally:
        conn.close()


def clean_test_database() -> None:
    conn = psycopg2.connect(
        host=os.getenv("DATABASE_HOST"),
        port=os.getenv("DATABASE_PORT"),
        database=TEST_DATABASE_NAME,
        user=os.getenv("DATABASE_USER"),
        password=os.getenv("DATABASE_PASSWORD"),
    )

    try:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM product_stock")
            cur.execute("DELETE FROM products")
            cur.execute(
                "DELETE FROM categories WHERE name != %s", (DEFAULT_CATEGORY_NAME,)
            )
        conn.commit()
    finally:
        conn.close()


@pytest.fixture(scope="session")  # Se llama una sola vez por ejecución
def client():
    create_test_database_if_needed()
    os.environ["DATABASE_NAME"] = TEST_DATABASE_NAME
    init_database()
    clean_test_database()

    from src.main.app import app

    return TestClient(app)


@pytest.fixture(autouse=True)  # Limpio antes de ejecutar cada test
def clean_database(client):
    clean_test_database()
