from src.main.errors_middleware.exception_mappers import ErrorMapper
from src.main.utils.constants import (
    ERROR_BAD_REQUEST,
    ERROR_CONFLICT,
    ERROR_NOT_FOUND,
    ERROR_TYPE,
)


class TestErrorMapper:
    def test_map_to_bad_request_status(self):
        result = ErrorMapper.map_to_bad_request("some detail", "/products")
        assert result.status == 400

    def test_map_to_bad_request_fields(self):
        result = ErrorMapper.map_to_bad_request("invalid price", "/products")
        assert result.title == ERROR_BAD_REQUEST
        assert result.type == ERROR_TYPE
        assert result.detail == "invalid price"
        assert result.instance == "/products"

    def test_map_to_not_found_status(self):
        result = ErrorMapper.map_to_not_found("not found", "/products/99")
        assert result.status == 404

    def test_map_to_not_found_fields(self):
        result = ErrorMapper.map_to_not_found("product missing", "/products/1")
        assert result.title == ERROR_NOT_FOUND
        assert result.type == ERROR_TYPE
        assert result.detail == "product missing"
        assert result.instance == "/products/1"

    def test_map_to_conflict_status(self):
        result = ErrorMapper.map_to_conflict("stock conflict", "/stock/1")
        assert result.status == 409

    def test_map_to_conflict_fields(self):
        result = ErrorMapper.map_to_conflict("insufficient stock", "/stock/1/adjust")
        assert result.title == ERROR_CONFLICT
        assert result.detail == "insufficient stock"
