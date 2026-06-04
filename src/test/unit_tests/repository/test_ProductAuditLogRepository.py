import json
from datetime import datetime

from src.main.repository.ProductAuditLogRepository import (
    ProductAuditLogRepository,
    _json_obj,
)
from src.test.unit_tests.helpers.db_mock import patch_db


class TestJsonObj:
    def test_none(self):
        assert _json_obj(None) is None

    def test_dict(self):
        assert _json_obj({"a": 1}) == {"a": 1}

    def test_str_json(self):
        assert _json_obj('{"x": 2}') == {"x": 2}

    def test_bytes_json(self):
        assert _json_obj(json.dumps({"y": 3}).encode()) == {"y": 3}

    def test_iterable_pairs(self):
        assert _json_obj([("k", "v")]) == {"k": "v"}


class TestProductAuditLogRepository:
    def test_insert(self):
        row = {
            "id": 1,
            "product_id": 10,
            "changed_by": "seller",
            "changed_at": datetime(2024, 1, 1),
            "previous_value": None,
            "new_value": {"title": "T"},
            "reason": "init",
        }
        with patch_db("src.main.repository.ProductAuditLogRepository") as (conn, cur):
            cur.fetchone.return_value = row
            result = ProductAuditLogRepository().insert(
                10, "seller", None, {"title": "T"}, "init"
            )
        assert result.product_id == 10
        assert result.new_value == {"title": "T"}
        conn.commit.assert_called_once()

    def test_list_by_product_id(self):
        row = {
            "id": 2,
            "product_id": 10,
            "changed_by": "admin",
            "changed_at": datetime(2024, 2, 1),
            "previous_value": '{"seller_enabled": true}',
            "new_value": '{"seller_enabled": false}',
            "reason": None,
        }
        with patch_db("src.main.repository.ProductAuditLogRepository") as (_, cur):
            cur.fetchall.return_value = [row]
            logs = ProductAuditLogRepository().list_by_product_id(10)
        assert len(logs) == 1
        assert logs[0].previous_value == {"seller_enabled": True}
