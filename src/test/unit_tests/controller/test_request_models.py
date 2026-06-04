import pytest
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


class TestProductRequest:
    def test_valid_request_ok(self):
        req = ProductRequest(
            seller_id="seller-1", title="T", description="D", price=10.0, stock=5
        )
        assert req.seller_id == "seller-1"

    def test_boolean_seller_id_raises(self):
        with pytest.raises(BadRequestException):
            ProductRequest(seller_id=True, title="T", description="D", price=10.0)

    def test_integer_seller_id_raises(self):
        with pytest.raises(BadRequestException):
            ProductRequest(seller_id=1, title="T", description="D", price=10.0)

    def test_boolean_price_raises(self):
        with pytest.raises(BadRequestException):
            ProductRequest(seller_id="seller-1", title="T", description="D", price=True)

    def test_string_price_raises(self):
        with pytest.raises(BadRequestException):
            ProductRequest(
                seller_id="seller-1", title="T", description="D", price="cheap"
            )

    def test_integer_title_raises(self):
        with pytest.raises(BadRequestException):
            ProductRequest(seller_id="seller-1", title=123, description="D", price=10.0)

    def test_boolean_description_raises(self):
        with pytest.raises(BadRequestException):
            ProductRequest(
                seller_id="seller-1", title="T", description=True, price=10.0
            )

    def test_integer_price_accepted(self):
        req = ProductRequest(
            seller_id="seller-1", title="T", description="D", price=9, stock=5
        )
        assert req.price == 9

    def test_float_price_accepted(self):
        req = ProductRequest(
            seller_id="seller-1", title="T", description="D", price=9.99, stock=5
        )
        assert req.price == 9.99

    def test_boolean_stock_raises(self):
        with pytest.raises(BadRequestException):
            ProductRequest(
                seller_id="seller-1", title="T", description="D", price=10.0, stock=True
            )


class TestUpdateProductRequest:
    def test_valid_request_ok(self):
        req = UpdateProductRequest(
            title="T", description="D", price=10.0, changed_by="seller-1"
        )
        assert req.price == 10.0
        assert req.changed_by == "seller-1"

    def test_boolean_price_raises(self):
        with pytest.raises(BadRequestException):
            UpdateProductRequest(
                title="T", description="D", price=True, changed_by="seller-1"
            )

    def test_string_price_raises(self):
        with pytest.raises(BadRequestException):
            UpdateProductRequest(
                title="T", description="D", price="free", changed_by="seller-1"
            )

    def test_integer_title_raises(self):
        with pytest.raises(BadRequestException):
            UpdateProductRequest(
                title=42, description="D", price=10.0, changed_by="seller-1"
            )

    def test_boolean_description_raises(self):
        with pytest.raises(BadRequestException):
            UpdateProductRequest(
                title="T", description=False, price=10.0, changed_by="seller-1"
            )

    def test_integer_price_accepted(self):
        req = UpdateProductRequest(
            title="T", description="D", price=5, changed_by="seller-1"
        )
        assert req.price == 5

    def test_float_price_accepted(self):
        req = UpdateProductRequest(
            title="T", description="D", price=5.5, changed_by="seller-1"
        )
        assert req.price == 5.5

    def test_empty_changed_by_raises(self):
        with pytest.raises(BadRequestException):
            UpdateProductRequest(title="T", description="D", price=10.0, changed_by=" ")
