import pytest
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.controller.model.product.request.ProductsRequestValidator import (
    validate_create_product,
    validate_update_product,
)
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


def make_create_request(**overrides):
    defaults = dict(
        seller_id="seller-1", title="Title", description="Desc", price=10.0, stock=5
    )
    defaults.update(overrides)
    return ProductRequest(**defaults)


def make_update_request(**overrides):
    defaults = dict(title="Title", description="Desc", price=10.0)
    defaults.update(overrides)
    return UpdateProductRequest(**defaults)


class TestValidateCreateProduct:
    def test_valid_request_does_not_raise(self):
        validate_create_product(make_create_request())

    def test_zero_price_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(price=0))

    def test_negative_price_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(price=-1.0))

    def test_empty_title_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(title=""))

    def test_whitespace_title_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(title="   "))

    def test_empty_seller_id_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(seller_id=""))

    def test_whitespace_seller_id_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(seller_id="   "))

    def test_empty_description_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(description=""))

    def test_whitespace_description_raises(self):
        with pytest.raises(BadRequestException):
            validate_create_product(make_create_request(description="   "))


class TestValidateUpdateProduct:
    def test_valid_request_does_not_raise(self):
        validate_update_product(make_update_request())

    def test_zero_price_raises(self):
        with pytest.raises(BadRequestException):
            validate_update_product(make_update_request(price=0))

    def test_negative_price_raises(self):
        with pytest.raises(BadRequestException):
            validate_update_product(make_update_request(price=-5.0))

    def test_empty_title_raises(self):
        with pytest.raises(BadRequestException):
            validate_update_product(make_update_request(title=""))

    def test_whitespace_title_raises(self):
        with pytest.raises(BadRequestException):
            validate_update_product(make_update_request(title="   "))

    def test_empty_description_raises(self):
        with pytest.raises(BadRequestException):
            validate_update_product(make_update_request(description=""))

    def test_whitespace_description_raises(self):
        with pytest.raises(BadRequestException):
            validate_update_product(make_update_request(description="   "))
