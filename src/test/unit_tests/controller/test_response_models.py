import pytest
from datetime import datetime
from src.main.service.model.Product import Product
from src.main.service.model.ProductImage import ProductImage
from src.main.controller.model.product.response.ProductResponse import ProductResponse
from src.main.controller.model.product.response.ProductDataResponse import (
    ProductDataResponse,
)
from src.main.controller.model.product.response.ProductListDataResponse import (
    PaginationMeta,
    ProductListDataResponse,
)
from src.main.controller.model.product.response.OrderByResponse import OrderByResponse


class TestProductResponse:
    @pytest.fixture
    def sample_product(self):
        return Product(
            id=1,
            seller_id="seller-2",
            title="Test",
            description="Desc",
            price=5.555,
            images=[
                ProductImage(id=10, url="https://example.com/p.jpg", display_order=0)
            ],
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 2),
        )

    def test_from_maps_all_fields(self, sample_product):
        response = ProductResponse.from_(sample_product)
        assert response.id == 1
        assert response.seller_id == "seller-2"
        assert response.title == "Test"
        assert response.description == "Desc"
        assert response.seller_enabled is True
        assert response.admin_enabled is True
        assert len(response.images) == 1
        assert response.images[0].url == "https://example.com/p.jpg"
        assert response.images[0].display_order == 0
        assert response.created_at == datetime(2024, 1, 1)
        assert response.updated_at == datetime(2024, 1, 2)

    def test_from_applies_round_up_to_price(self, sample_product):
        response = ProductResponse.from_(sample_product)
        assert response.price == 5.56

    def test_from_integer_price(self):
        product = Product(
            id=1,
            seller_id="seller-1",
            title="T",
            description="D",
            price=7,
            images=[ProductImage(id=1, url="https://example.com/x", display_order=0)],
        )
        response = ProductResponse.from_(product)
        assert response.price == 7.0

    def test_from_includes_category_when_present(self, sample_product):
        sample_product.category_id = 3
        sample_product.category_name = "Books"
        response = ProductResponse.from_(sample_product)
        assert response.category is not None
        assert response.category.id == 3
        assert response.category.name == "Books"


class TestProductDataResponse:
    def test_wraps_single_response(self):
        product = Product(
            id=1,
            seller_id="seller-1",
            title="T",
            description="D",
            price=10.0,
            images=[ProductImage(id=1, url="https://example.com/x", display_order=0)],
        )
        inner = ProductResponse.from_(product)
        wrapper = ProductDataResponse(data=inner)
        assert wrapper.data == inner


class TestProductListDataResponse:
    def test_wraps_list_of_responses(self):
        products = [
            Product(
                id=i,
                seller_id="seller-1",
                title=f"P{i}",
                description="D",
                price=10.0,
                images=[
                    ProductImage(id=i, url=f"https://example.com/{i}", display_order=0)
                ],
            )
            for i in range(1, 3)
        ]
        responses = [ProductResponse.from_(p) for p in products]
        pagination = PaginationMeta.from_(page=1, page_size=20, total=2)
        order_by = OrderByResponse(field="created_at", direction="DESC")
        wrapper = ProductListDataResponse(
            data=responses, pagination=pagination, order_by=order_by
        )
        assert len(wrapper.data) == 2
        assert wrapper.data[0].id == 1
        assert wrapper.data[1].id == 2

    def test_wraps_empty_list(self):
        pagination = PaginationMeta.from_(page=1, page_size=20, total=0)
        order_by = OrderByResponse(field="created_at", direction="DESC")
        wrapper = ProductListDataResponse(
            data=[], pagination=pagination, order_by=order_by
        )
        assert wrapper.data == []
