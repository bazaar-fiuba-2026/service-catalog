from fastapi.testclient import TestClient


class TestCategoriesIntegration:
    def test_list_categories_has_otros_seeded(self, client: TestClient):
        response = client.get("/categories")
        assert response.status_code == 200
        categories = response.json()["data"]
        names = [c["name"] for c in categories]
        assert "Otros" in names

    def test_create_category_ok(self, client: TestClient):
        response = client.post("/categories", json={"name": "Electrónica"})
        assert response.status_code == 201
        data = response.json()["data"]
        assert data["name"] == "Electrónica"
        assert "id" in data

    def test_create_category_appears_in_list(self, client: TestClient):
        client.post("/categories", json={"name": "Ropa"})

        response = client.get("/categories")
        assert response.status_code == 200
        names = [c["name"] for c in response.json()["data"]]
        assert "Ropa" in names

    def test_create_duplicate_category_returns_409(self, client: TestClient):
        client.post("/categories", json={"name": "Duplicada"})
        response = client.post("/categories", json={"name": "Duplicada"})
        assert response.status_code == 409

    def test_create_category_empty_name_returns_400(self, client: TestClient):
        response = client.post("/categories", json={"name": ""})
        assert response.status_code == 400

    def test_delete_category_ok(self, client: TestClient):
        create_response = client.post("/categories", json={"name": "AEliminar"})
        category_id = create_response.json()["data"]["id"]

        delete_response = client.delete(f"/categories/{category_id}")
        assert delete_response.status_code == 204

        get_response = client.get("/categories")
        names = [c["name"] for c in get_response.json()["data"]]
        assert "AEliminar" not in names

    def test_delete_otros_category_returns_400(self, client: TestClient):
        get_response = client.get("/categories")
        otros = next(c for c in get_response.json()["data"] if c["name"] == "Otros")

        response = client.delete(f"/categories/{otros['id']}")
        assert response.status_code == 400

    def test_delete_nonexistent_category_returns_404(self, client: TestClient):
        response = client.delete("/categories/99999")
        assert response.status_code == 404

    def test_delete_category_with_assigned_products_returns_409(
        self, client: TestClient
    ):
        create_cat = client.post("/categories", json={"name": "ConProductos"})
        category_id = create_cat.json()["data"]["id"]

        client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Producto en categoria",
                "description": "Desc",
                "price": 10.0,
                "stock": 5,
                "category_id": category_id,
            },
        )

        response = client.delete(f"/categories/{category_id}")
        assert response.status_code == 409
