from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.main.repository import db_utils
from src.main.utils.constants import CATEGORY_QUERIES_SUBDIRECTORY


class TestDbUtils:
    def test_get_queries_dir(self):
        path = db_utils.get_queries_dir(CATEGORY_QUERIES_SUBDIRECTORY)
        assert path.name == "category"
        assert path.parent.name == "queries"

    def test_load_query_reads_file(self):
        sql = db_utils.load_query(
            "get_all_categories.sql", CATEGORY_QUERIES_SUBDIRECTORY
        )
        assert "SELECT" in sql.upper()

    @patch("src.main.repository.db_utils.psycopg2.connect")
    def test_get_db_connection(self, mock_connect):
        db_utils.get_db_connection()
        mock_connect.assert_called_once()

    @patch("src.main.repository.db_utils.get_db_connection")
    @patch("src.main.repository.db_utils.load_query", return_value="SELECT 1")
    def test_init_database_success(self, _mock_load, mock_get_conn):
        conn = MagicMock()
        cur = MagicMock()
        conn.cursor.return_value = cur
        mock_get_conn.return_value = conn

        db_utils.init_database()

        conn.commit.assert_called_once()
        cur.close.assert_called_once()
        conn.close.assert_called_once()

    @patch("src.main.repository.db_utils.get_db_connection")
    @patch("src.main.repository.db_utils.load_query", return_value="SELECT 1")
    def test_init_database_failure_rolls_back(self, _mock_load, mock_get_conn):
        conn = MagicMock()
        cur = MagicMock()
        cur.execute.side_effect = RuntimeError("db error")
        conn.cursor.return_value = cur
        mock_get_conn.return_value = conn

        with pytest.raises(RuntimeError):
            db_utils.init_database()

        conn.rollback.assert_called_once()
