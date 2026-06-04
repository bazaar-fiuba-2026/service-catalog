import copy
import pytest
from unittest.mock import Mock, patch
from datetime import datetime
from src.main.service.ProductsService import ProductsService
from src.main.service.model.Product import Product
from src.main.service.model.ProductImage import ProductImage
from src.main.service.model.ProductAuditLog import ProductAuditLog
from src.main.controller.model.product.request.ProductRequest import ProductRequest
from src.main.controller.model.product.request.UpdateProductRequest import (
    UpdateProductRequest,
)
from src.main.errors_middleware.exceptions.NotFoundException import NotFoundError


class TestProductsService:
    @pytest.fixture
    def products_service(self):
        mock_repository = Mock()
        mock_category_repository = Mock()
        mock_audit_repository = Mock()
        from src.main.service.model.Category import Category

        mock_category_repository.get_by_name.return_value = Category(id=1, name="Otros")
        return ProductsService(
            repository=mock_repository,
            category_repository=mock_category_repository,
            audit_repository=mock_audit_repository,
        )

    @pytest.fixture
    def sample_product(self):
        return Product(
            id=1,
            seller_id="seller-1",
            title="Test Product",
            description="Test Description",
            price=99.99,
            images=[
                ProductImage(id=1, url="https://example.com/p.jpg", display_order=0)
            ],
            created_at=datetime(2024, 1, 1),
            updated_at=datetime(2024, 1, 1),
        )

    def test_create_product_ok(self, products_service, sample_product):
        rq = ProductRequest(
            seller_id="seller-1",
            title="Test Product",
            description="Test Description",
            price=99.99,
            stock=5,
        )
        products_service.repository.create.return_value = sample_product

        mock_stock = Mock()
        mock_stock.quantity = 5

        with patch("src.main.service.ProductsService.StockService") as mock_cls:
            mock_cls.return_value.create_stock.return_value = mock_stock
            result = products_service.create_product(rq)

        assert result == sample_product
        products_service.repository.create.assert_called_once()
        (product_arg,) = products_service.repository.create.call_args[0]
        assert product_arg.seller_id == "seller-1"
        assert product_arg.title == "Test Product"
        assert product_arg.description == "Test Description"
        assert product_arg.price == 99.99
        products_service.audit_repository.insert.assert_called_once()
        audit_kw = products_service.audit_repository.insert.call_args.kwargs
        assert audit_kw["changed_by"] == "seller-1"
        assert audit_kw["previous_value"] is None
        assert audit_kw["new_value"]["title"] == "Test Product"

    def test_create_product_with_zero_stock_raises_bad_request(self, products_service):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        rq = ProductRequest(
            seller_id="seller-1",
            title="Test",
            description="Test",
            price=10.0,
            stock=0,
        )
        with pytest.raises(BadRequestException):
            products_service.create_product(rq)

    def test_get_all_products_ok(self, products_service, sample_product):
        expected_products = [sample_product]
        products_service.repository.get_all.return_value = expected_products

        result = products_service.get_all_products()

        assert result == expected_products
        products_service.repository.get_all.assert_called_once()

    def test_get_all_products_empty_list_ok(self, products_service):
        products_service.repository.get_all.return_value = []

        result = products_service.get_all_products()

        assert result == []
        assert len(result) == 0
        products_service.repository.get_all.assert_called_once()

    def test_get_many_products_ok(self, products_service):
        large_list = [
            Product(
                id=i,
                seller_id="seller-1",
                title=f"Product {i}",
                description=f"Iteration {i}",
                price=10.0,
                images=[],
            )
            for i in range(1000)
        ]
        products_service.repository.get_all.return_value = large_list

        result = products_service.get_all_products()
        assert len(result) == 1000

    def test_get_product_by_id_ok(self, products_service, sample_product):
        product_id = 1
        products_service.repository.get_by_id.return_value = sample_product

        result = products_service.get_product_by_id(product_id)

        assert result == sample_product
        products_service.repository.get_by_id.assert_called_once_with(product_id)

    def test_get_product_by_id_not_found_error(self, products_service):
        product_id = 999
        products_service.repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            products_service.get_product_by_id(product_id)

        assert f"Product with id {product_id} not found" in str(exc_info.value)
        products_service.repository.get_by_id.assert_called_once_with(product_id)

    def test_update_product_ok(self, products_service, sample_product):
        product_id = 1
        rq = UpdateProductRequest(
            title="Updated Title",
            description="Updated Description",
            price=149.99,
            changed_by="seller-1",
            reason="price correction",
        )
        updated_product = Product(
            id=product_id,
            seller_id=sample_product.seller_id,
            title=rq.title,
            description=rq.description,
            price=rq.price,
            images=sample_product.images,
            category_id=1,
            created_at=sample_product.created_at,
            updated_at=datetime(2024, 1, 2),
        )
        products_service.repository.get_by_id.return_value = sample_product
        products_service.repository.update.return_value = updated_product

        result = products_service.update_product(product_id, rq)

        assert result == updated_product
        products_service.repository.update.assert_called_once_with(
            product_id=product_id,
            title=rq.title,
            description=rq.description,
            price=rq.price,
            category_id=None,
        )
        products_service.audit_repository.insert.assert_called_once()
        audit_kw = products_service.audit_repository.insert.call_args.kwargs
        assert audit_kw["changed_by"] == "seller-1"
        assert audit_kw["reason"] == "price correction"
        assert audit_kw["new_value"]["title"] == "Updated Title"

    def test_update_product_not_found_error(self, products_service):
        product_id = 999
        request = UpdateProductRequest(
            title="Updated Title",
            description="Updated Description",
            price=149.99,
            changed_by="seller-1",
        )
        products_service.repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            products_service.update_product(product_id, request)

        assert f"Product with id {product_id} not found" in str(exc_info.value)
        products_service.repository.update.assert_not_called()

    def test_delete_product_ok(self, products_service):
        product_id = 1
        products_service.repository.delete_by_id.return_value = True

        products_service.delete_product(product_id)

        products_service.repository.delete_by_id.assert_called_once_with(product_id)

    def test_delete_product_not_found_error(self, products_service):
        product_id = 999
        products_service.repository.delete_by_id.return_value = False

        with pytest.raises(NotFoundError) as exc_info:
            products_service.delete_product(product_id)

        assert f"Product with id {product_id} not found" in str(exc_info.value)
        products_service.repository.delete_by_id.assert_called_once_with(product_id)

    def test_set_product_seller_enabled_ok(self, products_service, sample_product):
        product_id = 1
        sample_product.seller_enabled = True
        sample_product.admin_enabled = True
        products_service.repository.get_by_id.return_value = sample_product
        toggled = copy.deepcopy(sample_product)
        toggled.seller_enabled = False
        products_service.repository.toggle_seller_enabled.return_value = toggled

        result = products_service.set_product_seller_enabled(
            product_id, False, "seller-1", reason="going on vacation"
        )

        assert result.seller_enabled is False
        products_service.repository.get_by_id.assert_called_once_with(product_id)
        products_service.repository.toggle_seller_enabled.assert_called_once_with(
            product_id, False
        )
        products_service.audit_repository.insert.assert_called_once()
        audit_kw = products_service.audit_repository.insert.call_args.kwargs
        assert audit_kw["changed_by"] == "seller-1"
        assert audit_kw["reason"] == "going on vacation"
        assert audit_kw["previous_value"] == {"seller_enabled": True}
        assert audit_kw["new_value"] == {"seller_enabled": False}

    def test_set_product_seller_disabled_ok(self, products_service, sample_product):
        product_id = 1
        sample_product.seller_enabled = False
        sample_product.admin_enabled = True
        products_service.repository.get_by_id.return_value = sample_product
        toggled = copy.deepcopy(sample_product)
        toggled.seller_enabled = True
        products_service.repository.toggle_seller_enabled.return_value = toggled

        result = products_service.set_product_seller_enabled(
            product_id, True, "seller-1"
        )

        assert result.seller_enabled is True
        products_service.repository.get_by_id.assert_called_once_with(product_id)
        products_service.repository.toggle_seller_enabled.assert_called_once_with(
            product_id, True
        )
        products_service.audit_repository.insert.assert_called_once()

    def test_set_product_seller_enabled_not_found_raises_not_found_error(
        self, products_service
    ):
        product_id = 999
        products_service.repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError) as exc_info:
            products_service.set_product_seller_enabled(product_id, True, "seller-1")

        assert f"Product with id {product_id} not found" in str(exc_info.value)
        products_service.repository.get_by_id.assert_called_once_with(product_id)
        products_service.repository.toggle_seller_enabled.assert_not_called()

    def test_set_product_seller_enabled_when_admin_disabled_raises_bad_request(
        self, products_service, sample_product
    ):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        sample_product.admin_enabled = False
        sample_product.seller_enabled = False
        products_service.repository.get_by_id.return_value = sample_product

        with pytest.raises(BadRequestException):
            products_service.set_product_seller_enabled(1, True, "seller-1")

        products_service.repository.toggle_seller_enabled.assert_not_called()

    def test_get_filtered_products_passes_sort_params_to_repository(
        self, products_service
    ):
        """Test que get_filtered_products pasa sort_by y sort_order al repository"""
        products_service.repository.get_filtered.return_value = ([], 0)

        products_service.get_filtered_products(sort_by="price", sort_order="ASC")

        products_service.repository.get_filtered.assert_called_once()
        call_kwargs = products_service.repository.get_filtered.call_args.kwargs
        assert call_kwargs["sort_by"] == "price"
        assert call_kwargs["sort_order"] == "ASC"

    def test_get_filtered_products_default_sort_params(self, products_service):
        """Test que los parámetros de sort tienen valores por defecto"""
        products_service.repository.get_filtered.return_value = ([], 0)

        products_service.get_filtered_products()

        call_kwargs = products_service.repository.get_filtered.call_args.kwargs
        assert call_kwargs["sort_by"] == "created_at"
        assert call_kwargs["sort_order"] == "DESC"

    def test_get_filtered_products_passes_price_range_to_repository(
        self, products_service
    ):
        products_service.repository.get_filtered.return_value = ([], 0)

        products_service.get_filtered_products(min_price=10.5, max_price=99.0)

        call_kwargs = products_service.repository.get_filtered.call_args.kwargs
        assert call_kwargs["min_price"] == 10.5
        assert call_kwargs["max_price"] == 99.0

    def test_get_filtered_products_passes_catalog_visibility_to_repository(
        self, products_service
    ):
        products_service.repository.get_filtered.return_value = ([], 0)

        products_service.get_filtered_products(catalog_visibility=False)

        call_kwargs = products_service.repository.get_filtered.call_args.kwargs
        assert call_kwargs["catalog_visibility"] is False

    def test_get_recommendations_by_category_delegates_to_repository(
        self, products_service, sample_product
    ):
        products_service.repository.get_recommendations_by_category.return_value = [
            sample_product
        ]

        result = products_service.get_recommendations_by_category([1, 2], 5)

        assert result == [sample_product]
        products_service.repository.get_recommendations_by_category.assert_called_once_with(
            [1, 2], 5
        )

    def test_set_product_admin_enabled_ok(self, products_service, sample_product):
        sample_product.admin_enabled = True
        products_service.repository.get_by_id.return_value = sample_product
        toggled = copy.deepcopy(sample_product)
        toggled.admin_enabled = False
        products_service.repository.toggle_admin_enabled.return_value = toggled

        result = products_service.set_product_admin_enabled(
            1, False, "admin-1", reason="policy"
        )

        assert result.admin_enabled is False
        products_service.repository.toggle_admin_enabled.assert_called_once_with(
            1, False
        )
        products_service.audit_repository.insert.assert_called_once()

    def test_set_product_admin_enabled_not_found(self, products_service):
        products_service.repository.get_by_id.return_value = None

        with pytest.raises(NotFoundError):
            products_service.set_product_admin_enabled(999, False, "admin-1")

        products_service.repository.toggle_admin_enabled.assert_not_called()

    def test_get_product_audit_history_not_found(self, products_service):
        products_service.repository.get_by_id.return_value = None
        with pytest.raises(NotFoundError):
            products_service.get_product_audit_history(42)

    def test_get_product_audit_history_delegates(
        self, products_service, sample_product
    ):
        products_service.repository.get_by_id.return_value = sample_product
        log = ProductAuditLog(
            id=1,
            product_id=1,
            changed_by="u",
            changed_at=datetime(2024, 1, 1),
            previous_value=None,
            new_value={"title": "T"},
        )
        products_service.audit_repository.list_by_product_id.return_value = [log]

        result = products_service.get_product_audit_history(1)

        assert result == [log]
        products_service.audit_repository.list_by_product_id.assert_called_once_with(1)

    def test_create_product_with_explicit_category_id(
        self, products_service, sample_product
    ):
        from src.main.service.model.Category import Category

        products_service.category_repository.get_by_id.return_value = Category(
            id=2, name="Books"
        )
        rq = ProductRequest(
            seller_id="seller-1",
            title="T",
            description="D",
            price=10.0,
            stock=3,
            category_id=2,
        )
        products_service.repository.create.return_value = sample_product
        with patch("src.main.service.ProductsService.StockService") as mock_cls:
            mock_cls.return_value.create_stock.return_value = Mock(quantity=3)
            products_service.create_product(rq)
        products_service.category_repository.get_by_id.assert_called_once_with(2)
        products_service.category_repository.get_by_name.assert_not_called()

    def test_create_product_unknown_category_raises(self, products_service):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        products_service.category_repository.get_by_id.return_value = None
        rq = ProductRequest(
            seller_id="s",
            title="T",
            description="D",
            price=10.0,
            stock=1,
            category_id=99,
        )
        with pytest.raises(BadRequestException):
            products_service.create_product(rq)

    def test_update_product_invalid_category_raises(
        self, products_service, sample_product
    ):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        products_service.repository.get_by_id.return_value = sample_product
        products_service.category_repository.get_by_id.return_value = None
        rq = UpdateProductRequest(
            title="T",
            description="D",
            price=10.0,
            changed_by="seller-1",
            category_id=99,
        )
        with pytest.raises(BadRequestException):
            products_service.update_product(1, rq)

    def test_update_product_repository_returns_none(
        self, products_service, sample_product
    ):
        products_service.repository.get_by_id.return_value = sample_product
        products_service.repository.update.return_value = None
        rq = UpdateProductRequest(
            title="T",
            description="D",
            price=10.0,
            changed_by="seller-1",
        )
        with pytest.raises(NotFoundError):
            products_service.update_product(1, rq)

    def test_set_product_seller_enabled_noop_when_unchanged(
        self, products_service, sample_product
    ):
        sample_product.seller_enabled = True
        sample_product.admin_enabled = True
        products_service.repository.get_by_id.return_value = sample_product
        result = products_service.set_product_seller_enabled(1, True, "seller-1")
        assert result is sample_product
        products_service.repository.toggle_seller_enabled.assert_not_called()

    def test_set_product_seller_enabled_toggle_returns_none(
        self, products_service, sample_product
    ):
        sample_product.seller_enabled = False
        sample_product.admin_enabled = True
        products_service.repository.get_by_id.return_value = sample_product
        products_service.repository.toggle_seller_enabled.return_value = None
        with pytest.raises(NotFoundError):
            products_service.set_product_seller_enabled(1, True, "seller-1")

    def test_set_product_admin_enabled_noop_when_unchanged(
        self, products_service, sample_product
    ):
        sample_product.admin_enabled = True
        products_service.repository.get_by_id.return_value = sample_product
        result = products_service.set_product_admin_enabled(1, True, "admin-1")
        assert result is sample_product
        products_service.repository.toggle_admin_enabled.assert_not_called()

    def test_set_product_admin_enabled_toggle_returns_none(
        self, products_service, sample_product
    ):
        sample_product.admin_enabled = True
        products_service.repository.get_by_id.return_value = sample_product
        products_service.repository.toggle_admin_enabled.return_value = None
        with pytest.raises(NotFoundError):
            products_service.set_product_admin_enabled(1, False, "admin-1")

    def test_upload_product_images_empty_raises(self, products_service):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        with pytest.raises(BadRequestException):
            products_service.upload_product_images(1, [])

    def test_upload_product_images_not_found(self, products_service):
        products_service.repository.get_by_id.return_value = None
        with pytest.raises(NotFoundError):
            products_service.upload_product_images(1, [(b"x", "a.jpg", "image/jpeg")])

    def test_upload_product_images_exceeds_max(self, products_service, sample_product):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        products_service.repository.get_by_id.return_value = sample_product
        products_service.repository.count_images.return_value = 5
        with pytest.raises(BadRequestException):
            products_service.upload_product_images(1, [(b"x", "a.jpg", "image/jpeg")])

    def test_upload_product_images_ok(self, products_service, sample_product):
        products_service.repository.get_by_id.side_effect = [
            sample_product,
            sample_product,
        ]
        products_service.repository.count_images.return_value = 0
        products_service.repository.max_display_order.return_value = -1
        with patch(
            "src.main.utils.storage_client.upload_image",
            return_value="https://cdn/img.jpg",
        ):
            result = products_service.upload_product_images(
                1, [(b"bytes", "pic.jpg", None)]
            )
        assert result == sample_product
        products_service.repository.append_product_images.assert_called_once()

    def test_reorder_product_images_not_found(self, products_service):
        products_service.repository.get_by_id.return_value = None
        with pytest.raises(NotFoundError):
            products_service.reorder_product_images(1, [1])

    def test_reorder_product_images_empty_gallery_with_ids_raises(
        self, products_service, sample_product
    ):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        sample_product.images = []
        products_service.repository.get_by_id.return_value = sample_product
        with pytest.raises(BadRequestException):
            products_service.reorder_product_images(1, [1])

    def test_reorder_product_images_empty_gallery_ok(
        self, products_service, sample_product
    ):
        sample_product.images = []
        products_service.repository.get_by_id.return_value = sample_product
        result = products_service.reorder_product_images(1, [])
        assert result is sample_product

    def test_reorder_product_images_duplicates_raises(
        self, products_service, sample_product
    ):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        products_service.repository.get_by_id.return_value = sample_product
        with pytest.raises(BadRequestException):
            products_service.reorder_product_images(1, [1, 1])

    def test_reorder_product_images_wrong_ids_raises(
        self, products_service, sample_product
    ):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        products_service.repository.get_by_id.return_value = sample_product
        with pytest.raises(BadRequestException):
            products_service.reorder_product_images(1, [99])

    def test_reorder_product_images_ok(self, products_service, sample_product):
        products_service.repository.get_by_id.side_effect = [
            sample_product,
            sample_product,
        ]
        result = products_service.reorder_product_images(1, [1])
        assert result == sample_product
        products_service.repository.reorder_product_images.assert_called_once_with(
            1, [1]
        )

    def test_delete_product_image_not_found_product(self, products_service):
        products_service.repository.get_by_id.return_value = None
        with pytest.raises(NotFoundError):
            products_service.delete_product_image(1, 10)

    def test_delete_product_image_not_found_image(
        self, products_service, sample_product
    ):
        products_service.repository.get_by_id.return_value = sample_product
        with pytest.raises(NotFoundError):
            products_service.delete_product_image(1, 99)

    def test_delete_product_image_last_image_raises(
        self, products_service, sample_product
    ):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        products_service.repository.get_by_id.return_value = sample_product
        with pytest.raises(BadRequestException):
            products_service.delete_product_image(1, 1)

    def test_delete_product_image_cover_raises(self, products_service, sample_product):
        from src.main.errors_middleware.exceptions.BadRequestException import (
            BadRequestException,
        )

        sample_product.images = [
            ProductImage(id=1, url="u1", display_order=0),
            ProductImage(id=2, url="u2", display_order=1),
        ]
        products_service.repository.get_by_id.return_value = sample_product
        with pytest.raises(BadRequestException):
            products_service.delete_product_image(1, 1)

    def test_delete_product_image_ok(self, products_service, sample_product):
        sample_product.images = [
            ProductImage(id=1, url="u1", display_order=0),
            ProductImage(id=2, url="u2", display_order=1),
        ]
        products_service.repository.get_by_id.return_value = sample_product
        products_service.repository.delete_product_image_and_renumber.return_value = (
            True
        )
        products_service.delete_product_image(1, 2)
        products_service.repository.delete_product_image_and_renumber.assert_called_once_with(
            1, 2
        )

    def test_delete_product_image_repo_returns_false(
        self, products_service, sample_product
    ):
        sample_product.images = [
            ProductImage(id=1, url="u1", display_order=0),
            ProductImage(id=2, url="u2", display_order=1),
        ]
        products_service.repository.get_by_id.return_value = sample_product
        products_service.repository.delete_product_image_and_renumber.return_value = (
            False
        )
        with pytest.raises(NotFoundError):
            products_service.delete_product_image(1, 2)
