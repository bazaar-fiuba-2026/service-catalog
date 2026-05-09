import threading

from fastapi.testclient import TestClient


class TestStockIntegration:
    def _create_product_with_stock(self, client: TestClient, stock: int = 50) -> dict:
        response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Producto con stock",
                "description": "Desc",
                "price": 10.0,
                "stock": stock,
            },
        )
        assert response.status_code == 201
        return response.json()["data"]

    def test_get_stock_ok(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        response = client.get(f"/products/{product['id']}/stock")
        assert response.status_code == 200
        data = response.json()["data"]
        assert data["product_id"] == product["id"]
        assert data["quantity"] == 50

    def test_get_stock_after_deletion_returns_404(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        client.delete(f"/products/{product['id']}/stock")

        response = client.get(f"/products/{product['id']}/stock")
        assert response.status_code == 404

    def test_increase_stock_ok(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        response = client.patch(
            f"/products/{product['id']}/stock",
            json={"operation": "increase", "amount": 10},
        )
        assert response.status_code == 200
        assert response.json()["data"]["quantity"] == 60

    def test_decrease_stock_ok(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        response = client.patch(
            f"/products/{product['id']}/stock",
            json={"operation": "decrease", "amount": 5},
        )
        assert response.status_code == 200
        assert response.json()["data"]["quantity"] == 45

    def test_decrease_stock_to_zero_ok(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=5)

        response = client.patch(
            f"/products/{product['id']}/stock",
            json={"operation": "decrease", "amount": 5},
        )
        assert response.status_code == 200
        assert response.json()["data"]["quantity"] == 0

    def test_decrease_stock_more_than_available_returns_409(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        response = client.patch(
            f"/products/{product['id']}/stock",
            json={"operation": "decrease", "amount": 9999},
        )
        assert response.status_code == 409

    def test_concurrent_decrease_last_unit_one_succeeds_one_conflict(
        self, client: TestClient
    ):
        product = self._create_product_with_stock(client, stock=1)
        url = f"/products/{product['id']}/stock"
        body = {"operation": "decrease", "amount": 1}
        status_codes = []
        lock = threading.Lock()

        def do_patch():
            r = client.patch(url, json=body)
            with lock:
                status_codes.append(r.status_code)

        t1 = threading.Thread(target=do_patch)
        t2 = threading.Thread(target=do_patch)
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        assert sorted(status_codes) == [200, 409]
        final = client.get(url)
        assert final.status_code == 200
        assert final.json()["data"]["quantity"] == 0

    def test_adjust_stock_invalid_operation_returns_400(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        response = client.patch(
            f"/products/{product['id']}/stock",
            json={"operation": "add", "amount": 5},
        )
        assert response.status_code == 400

    def test_adjust_stock_invalid_amount_returns_400(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        response = client.patch(
            f"/products/{product['id']}/stock",
            json={"operation": "increase", "amount": 0},
        )
        assert response.status_code == 400

    def test_delete_stock_ok(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        delete_response = client.delete(f"/products/{product['id']}/stock")
        assert delete_response.status_code == 204

        get_response = client.get(f"/products/{product['id']}/stock")
        assert get_response.status_code == 404

    def test_delete_already_deleted_stock_returns_404(self, client: TestClient):
        product = self._create_product_with_stock(client, stock=50)

        client.delete(f"/products/{product['id']}/stock")
        response = client.delete(f"/products/{product['id']}/stock")
        assert response.status_code == 404

    def test_create_product_with_stock_zero_returns_400(self, client: TestClient):
        response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Prod stock cero",
                "description": "Desc",
                "price": 10.0,
                "stock": 0,
            },
        )
        assert response.status_code == 400

    def test_create_product_with_negative_stock_returns_400(self, client: TestClient):
        response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Prod stock negativo",
                "description": "Desc",
                "price": 10.0,
                "stock": -1,
            },
        )
        assert response.status_code == 400
