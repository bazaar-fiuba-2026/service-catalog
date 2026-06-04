from datetime import datetime

from src.main.repository.StockRepository import StockRepository
from src.main.utils.constants import COL_PRODUCT_ID, COL_QUANTITY, COL_UPDATED_AT
from src.test.unit_tests.helpers.db_mock import patch_db


def _stock_row(product_id=1, quantity=10):
    return {
        COL_PRODUCT_ID: product_id,
        COL_QUANTITY: quantity,
        COL_UPDATED_AT: datetime(2024, 1, 1),
    }


class TestStockRepository:
    def test_create(self):
        with patch_db("src.main.repository.StockRepository") as (conn, cur):
            cur.fetchone.return_value = _stock_row()
            result = StockRepository().create(1, 10)
        assert result.quantity == 10
        conn.commit.assert_called_once()

    def test_get_by_product_id_found(self):
        with patch_db("src.main.repository.StockRepository") as (_, cur):
            cur.fetchone.return_value = _stock_row(2, 5)
            result = StockRepository().get_by_product_id(2)
        assert result.product_id == 2

    def test_get_by_product_id_not_found(self):
        with patch_db("src.main.repository.StockRepository") as (_, cur):
            cur.fetchone.return_value = None
            assert StockRepository().get_by_product_id(99) is None

    def test_update_found(self):
        with patch_db("src.main.repository.StockRepository") as (_, cur):
            cur.fetchone.return_value = _stock_row(quantity=20)
            result = StockRepository().update(1, 20)
        assert result.quantity == 20

    def test_update_not_found(self):
        with patch_db("src.main.repository.StockRepository") as (_, cur):
            cur.fetchone.return_value = None
            assert StockRepository().update(1, 20) is None

    def test_adjust_increase(self):
        with patch_db("src.main.repository.StockRepository") as (_, cur):
            cur.fetchone.return_value = _stock_row(quantity=15)
            result = StockRepository().adjust_increase(1, 5)
        assert result.quantity == 15

    def test_adjust_decrease(self):
        with patch_db("src.main.repository.StockRepository") as (_, cur):
            cur.fetchone.return_value = _stock_row(quantity=3)
            result = StockRepository().adjust_decrease(1, 2)
        assert result.quantity == 3

    def test_delete_by_product_id(self):
        with patch_db("src.main.repository.StockRepository") as (conn, cur):
            cur.rowcount = 1
            assert StockRepository().delete_by_product_id(1) is True
        conn.commit.assert_called_once()
