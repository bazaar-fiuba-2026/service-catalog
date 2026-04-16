from fastapi.testclient import TestClient


class TestProductsIntegration:
    def test_all_endpoints_ok(self, client: TestClient):
        # Get by id con inventario vacio devuelve 404
        get_by_id_response = client.get("/products/1")
        assert get_by_id_response.status_code == 404

        # Get all con inventario vacio devuelve lista vacia
        get_all_response = client.get("/products")
        assert get_all_response.status_code == 200
        assert get_all_response.json()["data"] == []

        product_payload = {
            "sellerId": 1,
            "title": "Producto lifecycle",
            "description": "Descripcion lifecycle",
            "price": 100.0,
        }

        # Agrego producto al inventario
        create_response = client.post("/products", json=product_payload)
        assert create_response.status_code == 201

        created_product = create_response.json()["data"]
        product_id = created_product["id"]

        # Get all devuelve ese producto
        get_all_after_create_response = client.get("/products")
        assert get_all_after_create_response.status_code == 200
        products_after_create = get_all_after_create_response.json()["data"]
        assert len(products_after_create) == 1
        assert products_after_create[0]["id"] == product_id
        assert products_after_create[0]["sellerId"] == product_payload["sellerId"]
        assert products_after_create[0]["title"] == product_payload["title"]
        assert products_after_create[0]["description"] == product_payload["description"]
        assert products_after_create[0]["price"] == product_payload["price"]

        update_payload = {
            "title": "Producto lifecycle editado",
            "description": "Descripcion lifecycle editada",
            "price": 150.0,
        }

        # Actualizo todos los campos del producto
        update_response = client.put(f"/products/{product_id}", json=update_payload)
        assert update_response.status_code == 200

        # Verifico que el producto se actualiza
        get_by_id_after_update_response = client.get(f"/products/{product_id}")
        assert get_by_id_after_update_response.status_code == 200
        updated_product = get_by_id_after_update_response.json()["data"]
        assert updated_product["id"] == product_id
        assert updated_product["sellerId"] == product_payload["sellerId"]
        assert updated_product["title"] == update_payload["title"]
        assert updated_product["description"] == update_payload["description"]
        assert updated_product["price"] == update_payload["price"]

        # Elimino ese producto
        delete_response = client.delete(f"/products/{product_id}")
        assert delete_response.status_code == 204

        # Hago un get por ese id y falla
        get_by_id_after_delete_response = client.get(f"/products/{product_id}")
        assert get_by_id_after_delete_response.status_code == 404

        # Hago get all y no hay mas productos
        get_all_after_delete_response = client.get("/products")
        assert get_all_after_delete_response.status_code == 200
        assert get_all_after_delete_response.json()["data"] == []

    def test_create_and_get_all_ok(self, client: TestClient):
        prod = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        post_response = client.post("/products", json=prod)
        assert post_response.status_code == 201
        created_product = post_response.json()["data"]

        get_response = client.get("/products")
        assert get_response.status_code == 200
        products = get_response.json()["data"]

        assert len(products) == 1
        assert products[0]["id"] == created_product["id"]
        assert products[0]["sellerId"] == prod["sellerId"]
        assert products[0]["title"] == prod["title"]
        assert products[0]["description"] == prod["description"]
        assert products[0]["price"] == prod["price"]

    def test_create_and_get_all_and_by_id_ok(self, client: TestClient):
        prod1 = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        prod2 = {
            "sellerId": 2,
            "title": "Producto 2",
            "description": "Descripcion 2",
            "price": 200.0,
        }

        first_response = client.post("/products", json=prod1)
        second_response = client.post("/products", json=prod2)

        assert first_response.status_code == 201
        assert second_response.status_code == 201

        first_product = first_response.json()["data"]
        second_product = second_response.json()["data"]

        get_all_response = client.get("/products")
        assert get_all_response.status_code == 200
        products = get_all_response.json()["data"]

        assert len(products) == 2
        product_ids = {product["id"] for product in products}
        assert first_product["id"] in product_ids
        assert second_product["id"] in product_ids

        first_by_id_response = client.get(f"/products/{first_product['id']}")
        second_by_id_response = client.get(f"/products/{second_product['id']}")

        assert first_by_id_response.status_code == 200
        assert second_by_id_response.status_code == 200
        assert first_by_id_response.json()["data"]["id"] == first_product["id"]
        assert second_by_id_response.json()["data"]["id"] == second_product["id"]

    def test_create_delete_and_get_ok(self, client: TestClient):
        prod = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        post_response = client.post("/products", json=prod)
        product_id = post_response.json()["data"]["id"]

        delete_response = client.delete(f"/products/{product_id}")
        assert delete_response.status_code == 204

        get_all_response = client.get("/products")
        assert get_all_response.status_code == 200
        assert get_all_response.json()["data"] == []

        get_by_id_response = client.get(f"/products/{product_id}")
        assert get_by_id_response.status_code == 404

    def test_create_product_with_zero_price_returns_400(self, client: TestClient):
        prod = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 0,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_empty_title_returns_400(self, client: TestClient):
        prod = {
            "sellerId": 1,
            "title": "",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_empty_description_returns_400(
        self, client: TestClient
    ):
        prod = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "",
            "price": 100.0,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_invalid_seller_returns_400(self, client: TestClient):
        prod = {
            "sellerId": 0,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_get_product_by_id_on_empty_database_returns_404(self, client: TestClient):
        response = client.get("/products/1")
        assert response.status_code == 404

    def test_delete_product_when_database_is_empty_returns_404(
        self, client: TestClient
    ):
        response = client.delete("/products/1")
        assert response.status_code == 404

    def test_create_two_products_update_one_and_get_all(self, client: TestClient):
        prod1 = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        prod2 = {
            "sellerId": 2,
            "title": "Producto 2",
            "description": "Descripcion 2",
            "price": 200.0,
        }

        first_response = client.post("/products", json=prod1)
        second_response = client.post("/products", json=prod2)

        first_product = first_response.json()["data"]
        second_product = second_response.json()["data"]

        update_payload = {
            "title": "Producto 1 editado",
            "description": "Descripcion 1 editada",
            "price": 250.0,
        }
        update_response = client.put(
            f"/products/{first_product['id']}",
            json=update_payload,
        )

        assert update_response.status_code == 200

        get_all_response = client.get("/products")
        assert get_all_response.status_code == 200
        products = get_all_response.json()["data"]

        assert len(products) == 2

        updated_product = next(
            product for product in products if product["id"] == first_product["id"]
        )
        untouched_product = next(
            product for product in products if product["id"] == second_product["id"]
        )

        assert updated_product["title"] == "Producto 1 editado"
        assert updated_product["description"] == "Descripcion 1 editada"
        assert updated_product["price"] == 250.0
        assert untouched_product["title"] == "Producto 2"
        assert untouched_product["description"] == "Descripcion 2"
        assert untouched_product["price"] == 200.0

    def test_update_product_with_zero_price_returns_400(self, client: TestClient):
        post_payload = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        post_response = client.post("/products", json=post_payload)
        product_id = post_response.json()["data"]["id"]

        update_payload = {
            "title": "Producto actualizado",
            "description": "Descripcion actualizada",
            "price": 0,
        }
        response = client.put(f"/products/{product_id}", json=update_payload)
        assert response.status_code == 400

    def test_update_product_with_empty_title_returns_400(self, client: TestClient):
        post_payload = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        post_response = client.post("/products", json=post_payload)
        product_id = post_response.json()["data"]["id"]

        update_payload = {
            "title": "",
            "description": "Descripcion actualizada",
            "price": 150.0,
        }
        response = client.put(f"/products/{product_id}", json=update_payload)
        assert response.status_code == 400

    def test_update_product_with_empty_description_returns_400(
        self, client: TestClient
    ):
        post_payload = {
            "sellerId": 1,
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
        }
        post_response = client.post("/products", json=post_payload)
        product_id = post_response.json()["data"]["id"]

        update_payload = {
            "title": "Producto actualizado",
            "description": "",
            "price": 150.0,
        }
        response = client.put(f"/products/{product_id}", json=update_payload)
        assert response.status_code == 400

    def test_update_product_when_database_is_empty_returns_404(
        self, client: TestClient
    ):
        prod = {
            "title": "Producto actualizado",
            "description": "Descripcion actualizada",
            "price": 150.0,
        }
        response = client.put("/products/1", json=prod)
        assert response.status_code == 404

    def test_create_product_with_boolean_seller_id_returns_400(
        self,
        client: TestClient,
    ):
        payload = {
            "sellerId": True,
            "title": "Prod con seller bool",
            "description": "Desc",
            "price": 10.0,
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 400

    def test_create_product_with_boolean_price_returns_400(
        self,
        client: TestClient,
    ):
        payload = {
            "sellerId": 1,
            "title": "Prod con price bool",
            "description": "Desc",
            "price": True,
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 400

    def test_update_product_with_boolean_price_returns_400(
        self,
        client: TestClient,
    ):
        # Creo un producto válido primero
        create_payload = {
            "sellerId": 1,
            "title": "Prod a actualizar",
            "description": "Desc",
            "price": 25.0,
        }
        create_resp = client.post("/products", json=create_payload)
        assert create_resp.status_code == 201
        product_id = create_resp.json()["data"]["id"]

        # Intento actualizar con price booleano
        update_payload = {
            "title": "Prod actualizado",
            "description": "Desc act",
            "price": True,
        }
        update_resp = client.put(f"/products/{product_id}", json=update_payload)
        assert update_resp.status_code == 400

    def test_create_product_with_integer_price_returns_201(
        self,
        client: TestClient,
    ):
        payload = {
            "sellerId": 1,
            "title": "Prod con price entero",
            "description": "Desc",
            "price": 9,
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 201
        assert resp.json()["data"]["price"] == 9.0

    def test_update_product_with_integer_price_returns_200(
        self,
        client: TestClient,
    ):
        create_payload = {
            "sellerId": 1,
            "title": "Prod a actualizar",
            "description": "Desc",
            "price": 25.0,
        }
        create_resp = client.post("/products", json=create_payload)
        assert create_resp.status_code == 201
        product_id = create_resp.json()["data"]["id"]

        update_payload = {
            "title": "Prod actualizado",
            "description": "Desc act",
            "price": 5,
        }
        update_resp = client.put(f"/products/{product_id}", json=update_payload)
        assert update_resp.status_code == 200
        assert update_resp.json()["data"]["price"] == 5.0


class TestProductsRoundingIntegration:
    def test_create_product_price_always_rounds_up_to_two_decimals(
        self,
        client: TestClient,
    ):
        payload = {
            "sellerId": 1,
            "title": "Prod rounding",
            "description": "Desc",
            "price": 5.555,  # debe ir a 5.56
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 201
        data = resp.json()["data"]
        assert data["price"] == 5.56

    def test_create_product_with_integer_price_is_stored_as_float(
        self,
        client: TestClient,
    ):
        payload = {
            "sellerId": 1,
            "title": "Prod price entero",
            "description": "Desc",
            "price": 7,  # entero, debe guardarse como 7.0
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 201
        data = resp.json()["data"]
        assert data["price"] == 7.0
        assert isinstance(data["price"], float)

    def test_products_post_with_text_plain_returns_400(self, client: TestClient):
        resp = client.post(
            "/products", content="titulo=abc", headers={"Content-Type": "text/plain"}
        )
        assert resp.status_code == 400

    def test_products_post_with_malformed_json_returns_400(self, client: TestClient):
        resp = client.post(
            "/products",
            content='{"sellerId": 1, "title": "x", }',
            headers={"Content-Type": "application/json"},
        )
        assert resp.status_code == 400
