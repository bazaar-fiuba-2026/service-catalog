import pytest
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.controller.model.product.request.ProductsRequestValidator import (
    validate_create_product,
    validate_update_product,
    validate_price_range,
    validate_sorting_params,
    parse_recommendations_product_ids,
)
from src.main.errors_middleware.exceptions.BadRequestException import (
    BadRequestException,
)


def make_create_request(**overrides):
    defaults = dict(
        seller_id="seller-1",
        title="Title",
        description="Desc",
        price=10.0,
        stock=5,
    )
    defaults.update(overrides)
    return ProductRequest(**defaults)


def make_update_request(**overrides):
    defaults = dict(title="Title", description="Desc", price=10.0, changed_by="user-1")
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


class TestValidateSortingParams:
    def test_valid_params_ok(self):
        validate_sorting_params("price", "ASC")

    def test_invalid_sort_by_raises(self):
        with pytest.raises(BadRequestException) as exc:
            validate_sorting_params("title", "DESC")
        assert "sort_by" in str(exc.value).lower()

    def test_invalid_sort_order_raises(self):
        with pytest.raises(BadRequestException) as exc:
            validate_sorting_params("price", "UP")
        assert "sort_order" in str(exc.value).lower()


class TestValidatePriceRange:
    def test_both_none_ok(self):
        validate_price_range(None, None)

    def test_only_min_ok(self):
        validate_price_range(10.0, None)

    def test_only_max_ok(self):
        validate_price_range(None, 99.99)

    def test_min_equal_max_ok(self):
        validate_price_range(50.0, 50.0)

    def test_min_greater_than_max_raises(self):
        with pytest.raises(BadRequestException) as exc:
            validate_price_range(200.0, 100.0)
        assert "min_price" in str(exc.value).lower()


class TestParseRecommendationsProductIds:
    def test_single_id(self):
        assert parse_recommendations_product_ids("42") == [42]

    def test_multiple_ids(self):
        assert parse_recommendations_product_ids("1, 2, 3") == [1, 2, 3]

    def test_empty_string_raises(self):
        with pytest.raises(BadRequestException):
            parse_recommendations_product_ids("")

    def test_whitespace_only_raises(self):
        with pytest.raises(BadRequestException):
            parse_recommendations_product_ids("   ,  , ")

    def test_none_raises(self):
        with pytest.raises(BadRequestException):
            parse_recommendations_product_ids(None)

    def test_invalid_token_raises(self):
        with pytest.raises(BadRequestException) as exc:
            parse_recommendations_product_ids("1,foo")
        assert "foo" in str(exc.value)
