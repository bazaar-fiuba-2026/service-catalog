import json
from datetime import datetime
from unittest.mock import MagicMock, patch

import pytest

from src.main.repository.ProductRepository import ProductRepository, _parse_row_images
from src.main.service.model.Product import Product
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
)
from src.test.unit_tests.helpers.db_mock import make_mock_db, patch_db


def _product_row(**overrides):
    base = {
        COL_ID: 1,
        COL_SELLER_ID: "seller-1",
        COL_TITLE: "T",
        COL_DESCRIPTION: "D",
        COL_PRICE: 10.5,
        COL_IMAGES: None,
        COL_CATEGORY_ID: 1,
        COL_CATEGORY_NAME: "Otros",
        COL_QUANTITY: 5,
        COL_ENABLED: True,
        COL_ADMIN_ENABLED: True,
        COL_CREATED_AT: datetime(2024, 1, 1),
        COL_UPDATED_AT: datetime(2024, 1, 2),
    }
    base.update(overrides)
    return base


class TestParseRowImages:
    def test_none(self):
        assert _parse_row_images({COL_IMAGES: None}) == []

    def test_empty_list(self):
        assert _parse_row_images({COL_IMAGES: []}) == []

    def test_json_string(self):
        raw = json.dumps([{"id": 1, "url": "http://x", "display_order": 0}])
        imgs = _parse_row_images({COL_IMAGES: raw})
        assert imgs[0].url == "http://x"

    def test_json_bytes(self):
        raw = json.dumps([{"id": 2, "url": "http://y", "display_order": 1}]).encode()
        imgs = _parse_row_images({COL_IMAGES: raw})
        assert imgs[0].id == 2


class TestProductRepository:
    def test_get_all(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchall.return_value = [_product_row()]
            products = ProductRepository().get_all()
        assert len(products) == 1
        assert products[0].title == "T"

    def test_get_by_id_found(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchone.return_value = _product_row()
            p = ProductRepository().get_by_id(1)
        assert p.id == 1

    def test_get_by_id_not_found(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchone.return_value = None
            assert ProductRepository().get_by_id(99) is None

    def test_count_images(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchone.return_value = {"cnt": 3}
            assert ProductRepository().count_images(1) == 3

    def test_count_images_empty(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchone.return_value = None
            assert ProductRepository().count_images(1) == 0

    def test_max_display_order(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchone.return_value = {"m": 2}
            assert ProductRepository().max_display_order(1) == 2

    def test_max_display_order_none(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchone.return_value = None
            assert ProductRepository().max_display_order(1) == -1

    def test_create_delegates_to_get_by_id(self):
        repo = ProductRepository()
        product = Product(
            seller_id="s",
            title="T",
            description="D",
            price=1.0,
            category_id=1,
        )
        created_row = _product_row(id=5)
        with patch.object(repo, "get_by_id", return_value=repo._row_to_product(created_row)) as mock_get:
            with patch_db("src.main.repository.ProductRepository") as (_, cur):
                cur.fetchone.return_value = {COL_ID: 5}
                result = repo.create(product)
        mock_get.assert_called_once_with(5)
        assert result.id == 5

    def test_delete_by_id_true(self):
        with patch_db("src.main.repository.ProductRepository") as (conn, cur):
            cur.rowcount = 1
            assert ProductRepository().delete_by_id(1) is True
        conn.commit.assert_called_once()

    def test_update_not_found(self):
        with patch_db("src.main.repository.ProductRepository") as (conn, cur):
            cur.rowcount = 0
            assert ProductRepository().update(1, "T", "D", 10.0) is None
        conn.commit.assert_called_once()

    def test_update_found(self):
        row = _product_row(title="Updated")
        conn, cur = make_mock_db()
        cur.rowcount = 1
        cur.fetchone.return_value = row
        with patch(
            "src.main.repository.ProductRepository.get_db_connection",
            return_value=conn,
        ):
            result = ProductRepository().update(1, "Updated", "D", 10.0)
        assert result.title == "Updated"

    def test_toggle_seller_enabled_true(self):
        row = _product_row()
        conn, cur = make_mock_db()
        cur.rowcount = 1
        cur.fetchone.return_value = row
        with patch(
            "src.main.repository.ProductRepository.get_db_connection",
            return_value=conn,
        ):
            result = ProductRepository().toggle_seller_enabled(1, True)
        assert result is not None

    def test_toggle_seller_enabled_not_found(self):
        conn, cur = make_mock_db()
        cur.rowcount = 0
        with patch(
            "src.main.repository.ProductRepository.get_db_connection",
            return_value=conn,
        ):
            assert ProductRepository().toggle_seller_enabled(99, False) is None

    def test_toggle_admin_enabled(self):
        row = _product_row(admin_enabled=False)
        conn, cur = make_mock_db()
        cur.rowcount = 1
        cur.fetchone.return_value = row
        with patch(
            "src.main.repository.ProductRepository.get_db_connection",
            return_value=conn,
        ):
            result = ProductRepository().toggle_admin_enabled(1, False)
        assert result.admin_enabled is False

    def test_get_filtered_minimal(self):
        conn, cur = make_mock_db()
        count_cur = MagicMock()
        count_cur.__enter__ = MagicMock(return_value=count_cur)
        count_cur.__exit__ = MagicMock(return_value=False)
        count_cur.fetchone.return_value = (1,)
        conn.cursor.side_effect = [count_cur, cur]
        cur.fetchall.return_value = [_product_row()]
        with patch(
            "src.main.repository.ProductRepository.get_db_connection",
            return_value=conn,
        ):
            products, total = ProductRepository().get_filtered()
        assert total == 1
        assert len(products) == 1

    def test_get_recommendations_by_category(self):
        with patch_db("src.main.repository.ProductRepository") as (_, cur):
            cur.fetchall.return_value = [_product_row()]
            result = ProductRepository().get_recommendations_by_category([1, 2], 5)
        assert len(result) == 1

    def test_append_product_images(self):
        with patch_db("src.main.repository.ProductRepository") as (conn, cur):
            cur.fetchone.return_value = {
                "id": 10,
                "url": "http://img",
                "display_order": 1,
            }
            imgs = ProductRepository().append_product_images(1, [("http://img", 1)])
        assert len(imgs) == 1
        conn.commit.assert_called_once()

    def test_delete_product_image_not_found(self):
        with patch_db("src.main.repository.ProductRepository") as (conn, cur):
            cur.fetchone.return_value = None
            assert ProductRepository().delete_product_image_and_renumber(1, 99) is False
        conn.rollback.assert_called_once()

    def test_delete_product_image_ok(self):
        conn, cur = make_mock_db()
        cur.fetchone.side_effect = [(1,), None]
        with patch(
            "src.main.repository.ProductRepository.get_db_connection",
            return_value=conn,
        ):
            assert ProductRepository().delete_product_image_and_renumber(1, 10) is True
        conn.commit.assert_called_once()

    def test_reorder_product_images(self):
        with patch(
            "src.main.repository.ProductRepository.execute_values"
        ) as mock_exec:
            with patch_db("src.main.repository.ProductRepository") as (conn, _):
                ProductRepository().reorder_product_images(1, [10, 11])
        conn.commit.assert_called_once()
        mock_exec.assert_called_once()
