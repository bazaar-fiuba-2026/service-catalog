from unittest.mock import patch

from src.main.repository.CategoryRepository import CategoryRepository
from src.main.utils.constants import COL_ID, COL_NAME
from src.test.unit_tests.helpers.db_mock import patch_db


class TestCategoryRepository:
    def test_row_to_category_via_get_all(self):
        row = {COL_ID: 1, COL_NAME: "Books"}
        with patch_db("src.main.repository.CategoryRepository") as (_, cur):
            cur.fetchall.return_value = [row]
            result = CategoryRepository().get_all()
        assert len(result) == 1
        assert result[0].id == 1
        assert result[0].name == "Books"

    def test_get_by_id_found(self):
        row = {COL_ID: 2, COL_NAME: "Otros"}
        with patch_db("src.main.repository.CategoryRepository") as (_, cur):
            cur.fetchone.return_value = row
            result = CategoryRepository().get_by_id(2)
        assert result.name == "Otros"

    def test_get_by_id_not_found(self):
        with patch_db("src.main.repository.CategoryRepository") as (_, cur):
            cur.fetchone.return_value = None
            assert CategoryRepository().get_by_id(99) is None

    def test_get_by_name_found(self):
        row = {COL_ID: 3, COL_NAME: "Tech"}
        with patch_db("src.main.repository.CategoryRepository") as (_, cur):
            cur.fetchone.return_value = row
            result = CategoryRepository().get_by_name("Tech")
        assert result.id == 3

    def test_create_returns_category(self):
        row = {COL_ID: 4, COL_NAME: "New"}
        with patch_db("src.main.repository.CategoryRepository") as (conn, cur):
            cur.fetchone.return_value = row
            result = CategoryRepository().create("New")
        assert result.name == "New"
        conn.commit.assert_called_once()

    def test_delete_by_id_true(self):
        with patch_db("src.main.repository.CategoryRepository") as (conn, cur):
            cur.rowcount = 1
            assert CategoryRepository().delete_by_id(1) is True
        conn.commit.assert_called_once()

    def test_delete_by_id_false(self):
        with patch_db("src.main.repository.CategoryRepository") as (_, cur):
            cur.rowcount = 0
            assert CategoryRepository().delete_by_id(1) is False

    def test_count_products(self):
        with patch_db("src.main.repository.CategoryRepository") as (_, cur):
            cur.fetchone.return_value = (7,)
            assert CategoryRepository().count_products(1) == 7
