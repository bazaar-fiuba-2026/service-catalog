"""Helpers to mock psycopg2 connections for repository unit tests."""

from contextlib import contextmanager
from unittest.mock import MagicMock, patch


def _wire_context_manager(obj: MagicMock) -> MagicMock:
    obj.__enter__ = MagicMock(return_value=obj)
    obj.__exit__ = MagicMock(return_value=False)
    return obj


def make_mock_db():
    """Return (conn, cur) mocks compatible with `with get_db_connection() as conn`."""
    cur = _wire_context_manager(MagicMock())
    conn = _wire_context_manager(MagicMock())
    conn.cursor.return_value = cur
    return conn, cur


@contextmanager
def patch_db(module_path: str):
    """Patch get_db_connection in the given module (e.g. CategoryRepository module)."""
    conn, cur = make_mock_db()
    with patch(f"{module_path}.get_db_connection", return_value=conn):
        yield conn, cur
