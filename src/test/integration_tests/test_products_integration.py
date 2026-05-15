from io import BytesIO
from unittest.mock import patch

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
            "seller_id": "seller-1",
            "title": "Producto lifecycle",
            "description": "Descripcion lifecycle",
            "price": 100.0,
            "stock": 5,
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
        assert products_after_create[0]["seller_id"] == product_payload["seller_id"]
        assert products_after_create[0]["title"] == product_payload["title"]
        assert products_after_create[0]["description"] == product_payload["description"]
        assert products_after_create[0]["price"] == product_payload["price"]

        update_payload = {
            "title": "Producto lifecycle editado",
            "description": "Descripcion lifecycle editada",
            "price": 150.0,
            "changed_by": "seller-1",
        }

        # Actualizo todos los campos del producto
        update_response = client.put(f"/products/{product_id}", json=update_payload)
        assert update_response.status_code == 200

        # Verifico que el producto se actualiza
        get_by_id_after_update_response = client.get(f"/products/{product_id}")
        assert get_by_id_after_update_response.status_code == 200
        updated_product = get_by_id_after_update_response.json()["data"]
        assert updated_product["id"] == product_id
        assert updated_product["seller_id"] == product_payload["seller_id"]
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
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
        }
        post_response = client.post("/products", json=prod)
        assert post_response.status_code == 201
        created_product = post_response.json()["data"]

        get_response = client.get("/products")
        assert get_response.status_code == 200
        products = get_response.json()["data"]

        assert len(products) == 1
        assert products[0]["id"] == created_product["id"]
        assert products[0]["seller_id"] == prod["seller_id"]
        assert products[0]["title"] == prod["title"]
        assert products[0]["description"] == prod["description"]
        assert products[0]["price"] == prod["price"]

    def test_create_and_get_all_and_by_id_ok(self, client: TestClient):
        prod1 = {
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
        }
        prod2 = {
            "seller_id": "seller-2",
            "title": "Producto 2",
            "description": "Descripcion 2",
            "price": 200.0,
            "stock": 3,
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
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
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
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 0,
            "stock": 5,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_zero_stock_returns_400(self, client: TestClient):
        prod = {
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 10.0,
            "stock": 0,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_negative_stock_returns_400(self, client: TestClient):
        prod = {
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 10.0,
            "stock": -1,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_empty_title_returns_400(self, client: TestClient):
        prod = {
            "seller_id": "seller-1",
            "title": "",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_empty_description_returns_400(
        self, client: TestClient
    ):
        prod = {
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "",
            "price": 100.0,
            "stock": 5,
        }
        response = client.post("/products", json=prod)
        assert response.status_code == 400

    def test_create_product_with_empty_seller_id_returns_400(self, client: TestClient):
        prod = {
            "seller_id": "",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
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
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
        }
        prod2 = {
            "seller_id": "seller-2",
            "title": "Producto 2",
            "description": "Descripcion 2",
            "price": 200.0,
            "stock": 3,
        }

        first_response = client.post("/products", json=prod1)
        second_response = client.post("/products", json=prod2)

        first_product = first_response.json()["data"]
        second_product = second_response.json()["data"]

        update_payload = {
            "title": "Producto 1 editado",
            "description": "Descripcion 1 editada",
            "price": 250.0,
            "changed_by": "seller-1",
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
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
        }
        post_response = client.post("/products", json=post_payload)
        product_id = post_response.json()["data"]["id"]

        update_payload = {
            "title": "Producto actualizado",
            "description": "Descripcion actualizada",
            "price": 0,
            "changed_by": "seller-1",
        }
        response = client.put(f"/products/{product_id}", json=update_payload)
        assert response.status_code == 400

    def test_update_product_with_empty_title_returns_400(self, client: TestClient):
        post_payload = {
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
        }
        post_response = client.post("/products", json=post_payload)
        product_id = post_response.json()["data"]["id"]

        update_payload = {
            "title": "",
            "description": "Descripcion actualizada",
            "price": 150.0,
            "changed_by": "seller-1",
        }
        response = client.put(f"/products/{product_id}", json=update_payload)
        assert response.status_code == 400

    def test_update_product_with_empty_description_returns_400(
        self, client: TestClient
    ):
        post_payload = {
            "seller_id": "seller-1",
            "title": "Producto 1",
            "description": "Descripcion 1",
            "price": 100.0,
            "stock": 5,
        }
        post_response = client.post("/products", json=post_payload)
        product_id = post_response.json()["data"]["id"]

        update_payload = {
            "title": "Producto actualizado",
            "description": "",
            "price": 150.0,
            "changed_by": "seller-1",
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
            "changed_by": "seller-1",
        }
        response = client.put("/products/1", json=prod)
        assert response.status_code == 404

    def test_create_product_with_boolean_seller_id_returns_400(
        self,
        client: TestClient,
    ):
        payload = {
            "seller_id": True,
            "title": "Prod con seller bool",
            "description": "Desc",
            "price": 10.0,
            "stock": 5,
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 400

    def test_create_product_with_boolean_price_returns_400(
        self,
        client: TestClient,
    ):
        payload = {
            "seller_id": "seller-1",
            "title": "Prod con price bool",
            "description": "Desc",
            "price": True,
            "stock": 5,
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 400

    def test_update_product_with_boolean_price_returns_400(
        self,
        client: TestClient,
    ):
        create_payload = {
            "seller_id": "seller-1",
            "title": "Prod a actualizar",
            "description": "Desc",
            "price": 25.0,
            "stock": 5,
        }
        create_resp = client.post("/products", json=create_payload)
        assert create_resp.status_code == 201
        product_id = create_resp.json()["data"]["id"]

        update_payload = {
            "title": "Prod actualizado",
            "description": "Desc act",
            "price": True,
            "changed_by": "seller-1",
        }
        update_resp = client.put(f"/products/{product_id}", json=update_payload)
        assert update_resp.status_code == 400

    def test_create_product_with_integer_price_returns_201(
        self,
        client: TestClient,
    ):
        payload = {
            "seller_id": "seller-1",
            "title": "Prod con price entero",
            "description": "Desc",
            "price": 9,
            "stock": 5,
        }
        resp = client.post("/products", json=payload)
        assert resp.status_code == 201
        assert resp.json()["data"]["price"] == 9.0

    def test_update_product_with_integer_price_returns_200(
        self,
        client: TestClient,
    ):
        create_payload = {
            "seller_id": "seller-1",
            "title": "Prod a actualizar",
            "description": "Desc",
            "price": 25.0,
            "stock": 5,
        }
        create_resp = client.post("/products", json=create_payload)
        assert create_resp.status_code == 201
        product_id = create_resp.json()["data"]["id"]

        update_payload = {
            "title": "Prod actualizado",
            "description": "Desc act",
            "price": 5,
            "changed_by": "seller-1",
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
            "seller_id": "seller-1",
            "title": "Prod rounding",
            "description": "Desc",
            "price": 5.555,
            "stock": 5,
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
            "seller_id": "seller-1",
            "title": "Prod price entero",
            "description": "Desc",
            "price": 7,
            "stock": 5,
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
            content='{"seller_id": "seller-1", "title": "x", }',
            headers={"Content-Type": "application/json"},
        )
        assert resp.status_code == 400


class TestProductsNewFieldsIntegration:
    def test_create_product_without_category_defaults_to_otros(
        self, client: TestClient
    ):
        response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Sin categoria",
                "description": "Desc",
                "price": 10.0,
                "stock": 5,
            },
        )
        assert response.status_code == 201
        data = response.json()["data"]
        assert data["category"]["name"] == "Otros"
        assert data["images"] == []
        assert data["stock"] == 5

    def test_create_product_with_stock_ok(self, client: TestClient):
        response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Con stock",
                "description": "Desc",
                "price": 99.0,
                "stock": 10,
            },
        )
        assert response.status_code == 201
        data = response.json()["data"]
        assert data["images"] == []
        assert data["stock"] == 10

    def test_create_product_without_images_returns_201(self, client: TestClient):
        response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Sin imagen",
                "description": "Desc",
                "price": 10.0,
                "stock": 5,
            },
        )
        assert response.status_code == 201
        assert response.json()["data"]["images"] == []

    def test_create_product_with_invalid_category_returns_400(self, client: TestClient):
        response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Cat invalida",
                "description": "Desc",
                "price": 10.0,
                "stock": 5,
                "category_id": 99999,
            },
        )
        assert response.status_code == 400

    def test_update_product_preserves_images_when_omitted(self, client: TestClient):
        create_response = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Con imagen",
                "description": "Desc",
                "price": 10.0,
                "stock": 5,
            },
        )
        product_id = create_response.json()["data"]["id"]

        with patch(
            "src.main.utils.storage_client.upload_image",
            return_value="https://example.com/img.jpg",
        ):
            patch_r = client.patch(
                f"/products/{product_id}/image",
                files=[("files", ("x.png", BytesIO(b"x"), "image/png"))],
            )
        assert patch_r.status_code == 200

        update_response = client.put(
            f"/products/{product_id}",
            json={
                "title": "Actualizado",
                "description": "Desc",
                "price": 15.0,
                "changed_by": "seller-1",
            },
        )
        assert update_response.status_code == 200
        images = update_response.json()["data"]["images"]
        cover = next(i for i in images if i["display_order"] == 0)
        assert cover["url"] == "https://example.com/img.jpg"


class TestProductImagesIntegration:
    def test_patch_image_uploads_multiple_files_returns_updated_product(
        self, client: TestClient
    ):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Galeria",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        assert create.status_code == 201
        pid = create.json()["data"]["id"]

        files = [
            ("files", ("a.png", BytesIO(b"fake-bytes-a"), "image/png")),
            ("files", ("b.png", BytesIO(b"fake-bytes-b"), "image/png")),
        ]
        with patch(
            "src.main.utils.storage_client.upload_image",
            side_effect=[
                "https://storage.example/extra-1.jpg",
                "https://storage.example/extra-2.jpg",
            ],
        ):
            patch_r = client.patch(f"/products/{pid}/image", files=files)

        assert patch_r.status_code == 200
        imgs = patch_r.json()["data"]["images"]
        assert len(imgs) == 2
        cover = next(i for i in imgs if i["display_order"] == 0)
        assert cover["url"] == "https://storage.example/extra-1.jpg"
        extras = [i for i in imgs if i["display_order"] != 0]
        assert len(extras) == 1
        assert extras[0]["url"] == "https://storage.example/extra-2.jpg"

    def test_delete_non_primary_returns_204(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Del img",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        with patch(
            "src.main.utils.storage_client.upload_image",
            side_effect=[
                "https://storage.example/a.jpg",
                "https://storage.example/x.jpg",
            ],
        ):
            client.patch(
                f"/products/{pid}/image",
                files=[
                    ("files", ("a.png", BytesIO(b"a"), "image/png")),
                    ("files", ("x.png", BytesIO(b"x"), "image/png")),
                ],
            )
        get_before = client.get(f"/products/{pid}").json()["data"]["images"]
        extra_id = next(i["id"] for i in get_before if i["display_order"] != 0)

        del_r = client.delete(f"/products/{pid}/images/{extra_id}")
        assert del_r.status_code == 204

        get_r = client.get(f"/products/{pid}")
        assert len(get_r.json()["data"]["images"]) == 1
        assert get_r.json()["data"]["images"][0]["display_order"] == 0

    def test_delete_cover_image_returns_400(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Two imgs",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        with patch(
            "src.main.utils.storage_client.upload_image",
            side_effect=["https://example.com/a.jpg", "https://example.com/b.jpg"],
        ):
            client.patch(
                f"/products/{pid}/image",
                files=[
                    ("files", ("a.png", BytesIO(b"a"), "image/png")),
                    ("files", ("b.png", BytesIO(b"b"), "image/png")),
                ],
            )
        cover_id = next(
            i["id"]
            for i in client.get(f"/products/{pid}").json()["data"]["images"]
            if i["display_order"] == 0
        )

        del_r = client.delete(f"/products/{pid}/images/{cover_id}")
        assert del_r.status_code == 400

    def test_delete_only_image_returns_400(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Primary only",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        with patch(
            "src.main.utils.storage_client.upload_image",
            return_value="https://example.com/p.jpg",
        ):
            client.patch(
                f"/products/{pid}/image",
                files=[("files", ("p.png", BytesIO(b"p"), "image/png"))],
            )
        only_id = client.get(f"/products/{pid}").json()["data"]["images"][0]["id"]

        del_r = client.delete(f"/products/{pid}/images/{only_id}")
        assert del_r.status_code == 400
        assert "at least one image" in del_r.json()["detail"].lower()

    def test_delete_unknown_image_id_returns_404(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "X",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        del_r = client.delete(f"/products/{pid}/images/999999")
        assert del_r.status_code == 404

    def test_add_images_beyond_max_returns_400(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Max",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        five_files = [
            ("files", (f"e{i}.png", BytesIO(bytes([i])), "image/png")) for i in range(5)
        ]
        with patch(
            "src.main.utils.storage_client.upload_image",
            side_effect=[f"https://storage.example/e{i}.jpg" for i in range(5)],
        ):
            r5 = client.patch(f"/products/{pid}/image", files=five_files)
        assert r5.status_code == 200

        with patch(
            "src.main.utils.storage_client.upload_image",
            return_value="https://storage.example/too-many.jpg",
        ):
            bad = client.patch(
                f"/products/{pid}/image",
                files=[("files", ("z.png", BytesIO(b"z"), "image/png"))],
            )
        assert bad.status_code == 400

    def test_reorder_product_images_updates_display_order(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Reorder me",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        with patch(
            "src.main.utils.storage_client.upload_image",
            side_effect=[
                "https://storage.example/a.jpg",
                "https://storage.example/b.jpg",
                "https://storage.example/c.jpg",
            ],
        ):
            client.patch(
                f"/products/{pid}/image",
                files=[
                    ("files", ("a.png", BytesIO(b"a"), "image/png")),
                    ("files", ("b.png", BytesIO(b"b"), "image/png")),
                    ("files", ("c.png", BytesIO(b"c"), "image/png")),
                ],
            )
        imgs_before = client.get(f"/products/{pid}").json()["data"]["images"]
        by_url = {i["url"]: i for i in imgs_before}
        id_a = by_url["https://storage.example/a.jpg"]["id"]
        id_b = by_url["https://storage.example/b.jpg"]["id"]
        id_c = by_url["https://storage.example/c.jpg"]["id"]

        reorder = client.patch(
            f"/products/{pid}/images/reorder",
            json={"image_ids": [id_c, id_a, id_b]},
        )
        assert reorder.status_code == 200
        imgs = sorted(
            reorder.json()["data"]["images"], key=lambda x: x["display_order"]
        )
        assert [i["url"] for i in imgs] == [
            "https://storage.example/c.jpg",
            "https://storage.example/a.jpg",
            "https://storage.example/b.jpg",
        ]
        assert [i["display_order"] for i in imgs] == [0, 1, 2]

    def test_reorder_product_images_wrong_ids_returns_400(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "R",
                "description": "D",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        with patch(
            "src.main.utils.storage_client.upload_image",
            side_effect=["https://x.jpg", "https://y.jpg"],
        ):
            client.patch(
                f"/products/{pid}/image",
                files=[
                    ("files", ("x.png", BytesIO(b"x"), "image/png")),
                    ("files", ("y.png", BytesIO(b"y"), "image/png")),
                ],
            )
        ids = [i["id"] for i in client.get(f"/products/{pid}").json()["data"]["images"]]
        bad = client.patch(
            f"/products/{pid}/images/reorder",
            json={"image_ids": [ids[0], 999999]},
        )
        assert bad.status_code == 400

    def test_reorder_product_images_duplicates_returns_400(self, client: TestClient):
        create = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "R2",
                "description": "D",
                "price": 10.0,
                "stock": 1,
            },
        )
        pid = create.json()["data"]["id"]
        with patch(
            "src.main.utils.storage_client.upload_image",
            side_effect=["https://x.jpg", "https://y.jpg"],
        ):
            client.patch(
                f"/products/{pid}/image",
                files=[
                    ("files", ("x.png", BytesIO(b"x"), "image/png")),
                    ("files", ("y.png", BytesIO(b"y"), "image/png")),
                ],
            )
        ids = [i["id"] for i in client.get(f"/products/{pid}").json()["data"]["images"]]
        bad = client.patch(
            f"/products/{pid}/images/reorder",
            json={"image_ids": [ids[0], ids[0]]},
        )
        assert bad.status_code == 400


class TestProductsFilteringIntegration:
    def _setup_products(self, client: TestClient) -> dict:
        cat_response = client.post("/categories", json={"name": "Electrónica"})
        category_id = cat_response.json()["data"]["id"]

        p1 = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Monitor 4K",
                "description": "Monitor de alta resolucion",
                "price": 450.0,
                "category_id": category_id,
                "stock": 10,
            },
        ).json()["data"]

        p2 = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Teclado mecanico",
                "description": "Teclado gaming",
                "price": 80.0,
                "category_id": category_id,
                "stock": 5,
            },
        ).json()["data"]

        p3 = client.post(
            "/products",
            json={
                "seller_id": "seller-2",
                "title": "Cargador generico",
                "description": "Cargador USB",
                "price": 12.99,
                "stock": 3,
            },
        ).json()["data"]

        return {"p1": p1, "p2": p2, "p3": p3, "category_id": category_id}

    def test_get_all_products_no_filters(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products")
        assert response.status_code == 200
        assert len(response.json()["data"]) == 3

    def test_search_by_title(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?search=teclado")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Teclado mecanico"

    def test_search_by_description(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?search=gaming")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Teclado mecanico"

    def test_filter_by_category(self, client: TestClient):
        setup = self._setup_products(client)

        response = client.get(f"/products?category_id={setup['category_id']}")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 2
        titles = {p["title"] for p in data}
        assert "Monitor 4K" in titles
        assert "Teclado mecanico" in titles

    def test_filter_in_stock(self, client: TestClient):
        setup = self._setup_products(client)

        # Sell out p2 and p3
        client.patch(
            f"/products/{setup['p2']['id']}/stock",
            json={"operation": "decrease", "amount": 5},
        )
        client.patch(
            f"/products/{setup['p3']['id']}/stock",
            json={"operation": "decrease", "amount": 3},
        )

        response = client.get("/products?in_stock=true")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Monitor 4K"

    def test_pagination(self, client: TestClient):
        self._setup_products(client)  # creates 3 products

        response = client.get("/products?page=1&page_size=2")
        assert response.status_code == 200
        body = response.json()
        assert len(body["data"]) == 2
        assert body["pagination"]["page"] == 1
        assert body["pagination"]["page_size"] == 2
        assert body["pagination"]["total"] == 3
        assert body["pagination"]["total_pages"] == 2

        response2 = client.get("/products?page=2&page_size=2")
        assert response2.status_code == 200
        body2 = response2.json()
        assert len(body2["data"]) == 1
        assert body2["pagination"]["page"] == 2
        assert body2["pagination"]["total"] == 3
        assert body2["pagination"]["total_pages"] == 2

    def test_fetch_by_ids(self, client: TestClient):
        setup = self._setup_products(client)
        ids = f"{setup['p1']['id']},{setup['p3']['id']}"

        response = client.get(f"/products?ids={ids}")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 2
        returned_ids = {p["id"] for p in data}
        assert setup["p1"]["id"] in returned_ids
        assert setup["p3"]["id"] in returned_ids

    def test_search_and_category_combined(self, client: TestClient):
        setup = self._setup_products(client)

        response = client.get(
            f"/products?search=teclado&category_id={setup['category_id']}"
        )
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Teclado mecanico"

    def test_category_and_in_stock_combined(self, client: TestClient):
        setup = self._setup_products(client)

        # Sell out p2 (Teclado mecanico, also in Electronica)
        client.patch(
            f"/products/{setup['p2']['id']}/stock",
            json={"operation": "decrease", "amount": 5},
        )

        response = client.get(
            f"/products?category_id={setup['category_id']}&in_stock=true"
        )
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Monitor 4K"

    def test_no_results_returns_empty_list(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?search=xyznonexistent")
        assert response.status_code == 200
        assert response.json()["data"] == []

    def test_filter_by_min_price(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?min_price=100")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Monitor 4K"
        assert data[0]["price"] == 450.0

    def test_filter_by_max_price(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?max_price=50")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Cargador generico"
        assert data[0]["price"] == 12.99

    def test_filter_by_price_range(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?min_price=50&max_price=100")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Teclado mecanico"
        assert data[0]["price"] == 80.0

    def test_filter_by_price_range_invalid_returns_400(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?min_price=200&max_price=100")
        assert response.status_code == 400

    def test_filter_search_and_price_range_combined(self, client: TestClient):
        self._setup_products(client)

        response = client.get("/products?search=teclado&min_price=50&max_price=100")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Teclado mecanico"

    def test_filter_by_ids_ignores_price_range(self, client: TestClient):
        setup = self._setup_products(client)
        ids = f"{setup['p3']['id']}"

        response = client.get(f"/products?ids={ids}&min_price=999999")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["id"] == setup["p3"]["id"]

    def test_search_is_accent_insensitive(self, client: TestClient):
        client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Teclado mecánico",
                "description": "Con switches azules",
                "price": 80.0,
                "stock": 5,
            },
        )

        # Search without accent matches title with accent
        response = client.get("/products?search=mecanico")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Teclado mecánico"

        # Search with accent also matches
        response_accented = client.get("/products?search=mecánico")
        assert response_accented.status_code == 200
        assert len(response_accented.json()["data"]) == 1

    def test_catalog_excludes_sold_out_products_by_default(self, client: TestClient):
        resp = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Producto agotado",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        product_id = resp.json()["data"]["id"]

        client.patch(
            f"/products/{product_id}/stock",
            json={"operation": "decrease", "amount": 1},
        )

        response = client.get("/products")
        assert response.status_code == 200
        assert response.json()["data"] == []

    def test_catalog_includes_sold_out_when_in_stock_false(self, client: TestClient):
        resp = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Producto agotado",
                "description": "Desc",
                "price": 10.0,
                "stock": 1,
            },
        )
        product_id = resp.json()["data"]["id"]

        client.patch(
            f"/products/{product_id}/stock",
            json={"operation": "decrease", "amount": 1},
        )

        response = client.get("/products?in_stock=false")
        assert response.status_code == 200
        assert len(response.json()["data"]) == 1


class TestProductAuditHistoryIntegration:
    def test_get_product_history_returns_entries_newest_first(self, client: TestClient):
        post = client.post(
            "/products",
            json={
                "seller_id": "seller-audit",
                "title": "Audit me",
                "description": "D",
                "price": 10.0,
                "stock": 2,
            },
        )
        assert post.status_code == 201
        pid = post.json()["data"]["id"]

        client.put(
            f"/products/{pid}",
            json={
                "title": "Audit me updated",
                "description": "D",
                "price": 11.0,
                "changed_by": "seller-audit",
                "reason": "adjust price",
            },
        )
        client.patch(
            f"/products/{pid}/seller-enabled",
            json={
                "seller_enabled": False,
                "changed_by": "seller-audit",
                "reason": "pause",
            },
        )

        r = client.get(f"/products/{pid}/history")
        assert r.status_code == 200
        entries = r.json()["data"]
        assert len(entries) == 3
        assert entries[0]["new_value"]["seller_enabled"] is False
        assert entries[0]["reason"] == "pause"
        assert entries[0]["changed_by"] == "seller-audit"
        assert entries[-1]["previous_value"] is None
        assert entries[-1]["new_value"]["title"] == "Audit me"

    def test_get_product_history_unknown_product_returns_404(self, client: TestClient):
        r = client.get("/products/999999/history")
        assert r.status_code == 404


class TestProductsEnabledIntegration:
    def _create_product(self, client: TestClient, title: str = "Producto test") -> dict:
        resp = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": title,
                "description": "Descripcion test",
                "price": 50.0,
                "stock": 5,
            },
        )
        assert resp.status_code == 201
        return resp.json()["data"]

    def test_create_product_has_seller_enabled_true_by_default(
        self, client: TestClient
    ):
        product = self._create_product(client)
        assert product["seller_enabled"] is True
        assert product["admin_enabled"] is True

    def test_disable_product_returns_200_with_seller_enabled_false(
        self, client: TestClient
    ):
        product = self._create_product(client)

        response = client.patch(
            f"/products/{product['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )
        assert response.status_code == 200
        assert response.json()["data"]["seller_enabled"] is False

    def test_reenable_product_returns_200_with_seller_enabled_true(
        self, client: TestClient
    ):
        product = self._create_product(client)
        client.patch(
            f"/products/{product['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.patch(
            f"/products/{product['id']}/seller-enabled",
            json={"seller_enabled": True, "changed_by": "seller-1"},
        )
        assert response.status_code == 200
        assert response.json()["data"]["seller_enabled"] is True
        assert response.json()["data"]["admin_enabled"] is True

    def test_seller_cannot_reenable_when_admin_disabled(self, client: TestClient):
        product = self._create_product(client)
        client.patch(
            f"/products/{product['id']}/admin-enabled",
            json={"admin_enabled": False, "changed_by": "admin-1"},
        )

        response = client.patch(
            f"/products/{product['id']}/seller-enabled",
            json={"seller_enabled": True, "changed_by": "seller-1"},
        )
        assert response.status_code == 400

    def test_set_admin_enabled_returns_200(self, client: TestClient):
        product = self._create_product(client)
        response = client.patch(
            f"/products/{product['id']}/admin-enabled",
            json={"admin_enabled": False, "changed_by": "admin-1"},
        )
        assert response.status_code == 200
        assert response.json()["data"]["admin_enabled"] is False

    def test_disabled_product_excluded_from_catalog(self, client: TestClient):
        product = self._create_product(client)
        client.patch(
            f"/products/{product['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get("/products")
        assert response.status_code == 200
        assert response.json()["data"] == []

    def test_admin_disabled_product_excluded_from_catalog(self, client: TestClient):
        product = self._create_product(client)
        client.patch(
            f"/products/{product['id']}/admin-enabled",
            json={"admin_enabled": False, "changed_by": "admin-1"},
        )

        response = client.get("/products")
        assert response.status_code == 200
        assert response.json()["data"] == []

    def test_disabled_product_still_accessible_by_id(self, client: TestClient):
        product = self._create_product(client)
        client.patch(
            f"/products/{product['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get(f"/products/{product['id']}")
        assert response.status_code == 200
        assert response.json()["data"]["seller_enabled"] is False

    def test_only_disabled_product_excluded_from_catalog(self, client: TestClient):
        p1 = self._create_product(client, title="Producto habilitado")
        p2 = self._create_product(client, title="Producto deshabilitado")
        client.patch(
            f"/products/{p2['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get("/products")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["id"] == p1["id"]

    def test_disabled_product_excluded_from_search(self, client: TestClient):
        product = self._create_product(client, title="Producto buscable")
        client.patch(
            f"/products/{product['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get("/products?search=buscable")
        assert response.status_code == 200
        assert response.json()["data"] == []

    def test_toggle_seller_enabled_on_nonexistent_product_returns_404(
        self, client: TestClient
    ):
        response = client.patch(
            "/products/99999/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )
        assert response.status_code == 404

    def test_toggle_admin_enabled_on_nonexistent_product_returns_404(
        self, client: TestClient
    ):
        response = client.patch(
            "/products/99999/admin-enabled",
            json={"admin_enabled": False, "changed_by": "admin-1"},
        )
        assert response.status_code == 404

    def test_catalog_visibility_false_lists_hidden_products(self, client: TestClient):
        p1 = self._create_product(client, title="Visible")
        p2 = self._create_product(client, title="Oculto")
        client.patch(
            f"/products/{p2['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get("/products?catalog_visibility=false")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["id"] == p2["id"]


class TestProductsSellerFilterIntegration:
    def _create_product(self, client: TestClient, seller_id: str, title: str) -> dict:
        resp = client.post(
            "/products",
            json={
                "seller_id": seller_id,
                "title": title,
                "description": "Descripcion test",
                "price": 50.0,
                "stock": 5,
            },
        )
        assert resp.status_code == 201
        return resp.json()["data"]

    def test_filter_by_seller_id_returns_only_that_sellers_products(
        self, client: TestClient
    ):
        p1 = self._create_product(client, "seller-1", "Producto seller 1")
        self._create_product(client, "seller-2", "Producto seller 2")

        response = client.get("/products?seller_id=seller-1")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["id"] == p1["id"]
        assert data[0]["seller_id"] == "seller-1"

    def test_filter_by_seller_id_with_no_products_returns_empty(
        self, client: TestClient
    ):
        self._create_product(client, "seller-1", "Producto seller 1")

        response = client.get("/products?seller_id=seller-999")
        assert response.status_code == 200
        assert response.json()["data"] == []

    def test_filter_by_seller_id_combined_with_search(self, client: TestClient):
        self._create_product(client, "seller-1", "Laptop gamer")
        self._create_product(client, "seller-1", "Monitor 4K")
        self._create_product(client, "seller-2", "Laptop barata")

        response = client.get("/products?seller_id=seller-1&search=laptop")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["title"] == "Laptop gamer"

    def test_filter_by_seller_id_includes_hidden_when_catalog_visibility_omitted(
        self, client: TestClient
    ):
        p1 = self._create_product(client, "seller-1", "Producto activo")
        p2 = self._create_product(client, "seller-1", "Producto deshabilitado")
        client.patch(
            f"/products/{p2['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get("/products?seller_id=seller-1")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 2
        ids = {p["id"] for p in data}
        assert p1["id"] in ids
        assert p2["id"] in ids

    def test_filter_by_seller_id_catalog_visibility_true_only_public_catalog(
        self, client: TestClient
    ):
        p1 = self._create_product(client, "seller-1", "Producto activo")
        p2 = self._create_product(client, "seller-1", "Producto deshabilitado")
        client.patch(
            f"/products/{p2['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get("/products?seller_id=seller-1&catalog_visibility=true")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["id"] == p1["id"]

    def test_filter_by_seller_id_catalog_visibility_false_lists_not_in_public_catalog(
        self, client: TestClient
    ):
        p1 = self._create_product(client, "seller-1", "Producto activo")
        p2 = self._create_product(client, "seller-1", "Producto deshabilitado")
        client.patch(
            f"/products/{p2['id']}/seller-enabled",
            json={"seller_enabled": False, "changed_by": "seller-1"},
        )

        response = client.get("/products?seller_id=seller-1&catalog_visibility=false")
        assert response.status_code == 200
        data = response.json()["data"]
        assert len(data) == 1
        assert data[0]["id"] == p2["id"]


class TestProductsOrderingIntegration:
    def _create_product(self, client: TestClient, price: float, title: str) -> dict:
        resp = client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": title,
                "description": "Descripcion test",
                "price": price,
                "stock": 5,
            },
        )
        assert resp.status_code == 201
        return resp.json()["data"]

    def test_get_all_products_default_order_by_created_at_desc(
        self, client: TestClient
    ):
        """Test que sin parámetros, ordena por created_at DESC (más reciente primero)"""
        p1 = self._create_product(client, 100.0, "Producto A")
        p2 = self._create_product(client, 50.0, "Producto B")
        p3 = self._create_product(client, 75.0, "Producto C")

        response = client.get("/products")
        assert response.status_code == 200
        data = response.json()

        # Verificar defaults en order_by
        assert data["order_by"]["field"] == "created_at"
        assert data["order_by"]["direction"] == "DESC"

        # El más reciente (p3) debe ser primero
        assert data["data"][0]["id"] == p3["id"]
        assert data["data"][1]["id"] == p2["id"]
        assert data["data"][2]["id"] == p1["id"]

    def test_get_all_products_sorts_by_price_ascending(self, client: TestClient):
        """Test que los productos se ordenan por precio ASC (más baratos primero)"""
        self._create_product(client, 100.0, "Producto A")
        self._create_product(client, 50.0, "Producto B")
        self._create_product(client, 75.0, "Producto C")

        response = client.get("/products?order_by_field=price&order_by_direction=ASC")
        assert response.status_code == 200
        data = response.json()

        # Verificar order_by en response
        assert data["order_by"]["field"] == "price"
        assert data["order_by"]["direction"] == "ASC"

        # Verificar orden de precios
        assert data["data"][0]["price"] == 50.0
        assert data["data"][1]["price"] == 75.0
        assert data["data"][2]["price"] == 100.0

    def test_get_all_products_sorts_by_price_descending(self, client: TestClient):
        """Test que los productos se ordenan por precio DESC (más caros primero)"""
        self._create_product(client, 100.0, "Producto A")
        self._create_product(client, 50.0, "Producto B")
        self._create_product(client, 75.0, "Producto C")

        response = client.get("/products?order_by_field=price&order_by_direction=DESC")
        assert response.status_code == 200
        data = response.json()

        assert data["order_by"]["field"] == "price"
        assert data["order_by"]["direction"] == "DESC"

        # Verificar orden de precios DESC
        assert data["data"][0]["price"] == 100.0
        assert data["data"][1]["price"] == 75.0
        assert data["data"][2]["price"] == 50.0

    def test_get_all_products_sorts_by_created_at_ascending(self, client: TestClient):
        """Test que los productos se ordenan por created_at ASC (más antiguos primero)"""
        p1 = self._create_product(client, 100.0, "Producto A")
        p2 = self._create_product(client, 50.0, "Producto B")
        p3 = self._create_product(client, 75.0, "Producto C")

        response = client.get(
            "/products?order_by_field=created_at&order_by_direction=ASC"
        )
        assert response.status_code == 200
        data = response.json()

        assert data["order_by"]["field"] == "created_at"
        assert data["order_by"]["direction"] == "ASC"

        # El más antiguo (p1) debe ser primero
        assert data["data"][0]["id"] == p1["id"]
        assert data["data"][1]["id"] == p2["id"]
        assert data["data"][2]["id"] == p3["id"]

    def test_get_all_products_invalid_sort_field_returns_400(self, client: TestClient):
        """Test que rechaza campos no permitidos"""
        response = client.get(
            "/products?order_by_field=seller_id&order_by_direction=ASC"
        )
        assert response.status_code == 400

    def test_get_all_products_invalid_sort_direction_returns_400(
        self, client: TestClient
    ):
        """Test que rechaza direcciones no permitidas"""
        response = client.get(
            "/products?order_by_field=price&order_by_direction=INVALID"
        )
        assert response.status_code == 400

    def test_get_all_products_sorts_by_price_with_filters(self, client: TestClient):
        """Test que el ordenamiento funciona junto con otros filtros"""
        # Crear categoría
        cat_response = client.post("/categories", json={"name": "Electrónica"})
        category_id = cat_response.json()["data"]["id"]

        # Crear productos en diferentes categorías
        client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Monitor",
                "description": "Monitor 4K",
                "price": 100.0,
                "category_id": category_id,
                "stock": 5,
            },
        )
        client.post(
            "/products",
            json={
                "seller_id": "seller-1",
                "title": "Teclado",
                "description": "Teclado mecanico",
                "price": 50.0,
                "category_id": category_id,
                "stock": 5,
            },
        )
        # Producto sin categoría (Otros)
        client.post(
            "/products",
            json={
                "seller_id": "seller-2",
                "title": "Cable",
                "description": "Cable USB",
                "price": 200.0,
                "stock": 3,
            },
        )

        # Filtrar por categoría + ordenar por precio ASC
        response = client.get(
            f"/products?category_id={category_id}&order_by_field=price&order_by_direction=ASC"
        )

        assert response.status_code == 200
        data = response.json()

        # Solo debe retornar 2 productos de la categoría
        assert len(data["data"]) == 2
        assert data["data"][0]["price"] == 50.0
        assert data["data"][1]["price"] == 100.0
        assert data["order_by"]["field"] == "price"
        assert data["order_by"]["direction"] == "ASC"

    def test_order_by_appears_in_response(self, client: TestClient):
        """Test que order_by siempre aparece en la response"""
        self._create_product(client, 100.0, "Producto A")

        response = client.get("/products")
        assert response.status_code == 200
        data = response.json()

        assert "order_by" in data
        assert "field" in data["order_by"]
        assert "direction" in data["order_by"]


class TestProductsRecommendationsIntegration:
    def test_recommendations_returns_peer_same_category(self, client: TestClient):
        cat = client.post("/categories", json={"name": "RecsElectrónica"})
        assert cat.status_code == 201
        category_id = cat.json()["data"]["id"]

        payload = {
            "seller_id": "seller-1",
            "description": "Desc",
            "price": 10.0,
            "stock": 5,
            "category_id": category_id,
        }
        p_a = client.post("/products", json={**payload, "title": "Producto A"}).json()[
            "data"
        ]
        p_b = client.post("/products", json={**payload, "title": "Producto B"}).json()[
            "data"
        ]

        r = client.get(f"/products/recommendations?ids={p_a['id']}")
        assert r.status_code == 200
        body = r.json()
        assert "recommendations" in body["data"]
        recs = body["data"]["recommendations"]
        assert len(recs) == 2
        returned_ids = [p["id"] for p in recs]
        assert returned_ids == [p_b["id"], p_a["id"]]
        assert all(p["category"]["id"] == category_id for p in recs)

    def test_recommendations_include_input_ids_when_only_products_in_category(
        self, client: TestClient
    ):
        cat = client.post("/categories", json={"name": "RecsOnlyPair"})
        category_id = cat.json()["data"]["id"]
        payload = {
            "seller_id": "seller-1",
            "description": "Desc",
            "price": 10.0,
            "stock": 5,
            "category_id": category_id,
        }
        p_a = client.post("/products", json={**payload, "title": "A"}).json()["data"]
        p_b = client.post("/products", json={**payload, "title": "B"}).json()["data"]

        r = client.get(f"/products/recommendations?ids={p_a['id']},{p_b['id']}")
        assert r.status_code == 200
        recs = r.json()["data"]["recommendations"]
        assert len(recs) == 2
        assert {p["id"] for p in recs} == {p_a["id"], p_b["id"]}

    def test_recommendations_unknown_ids_returns_empty(self, client: TestClient):
        r = client.get("/products/recommendations?ids=999999,999998")
        assert r.status_code == 200
        assert r.json()["data"]["recommendations"] == []

    def test_recommendations_respects_limit(self, client: TestClient):
        cat = client.post("/categories", json={"name": "RecsLimit"})
        category_id = cat.json()["data"]["id"]
        base = {
            "seller_id": "seller-1",
            "description": "D",
            "price": 1.0,
            "stock": 1,
            "category_id": category_id,
        }
        seed = client.post("/products", json={**base, "title": "Seed"}).json()["data"]
        for i in range(7):
            client.post("/products", json={**base, "title": f"Extra{i}"})

        r = client.get(f"/products/recommendations?ids={seed['id']}&limit=3")
        assert r.status_code == 200
        assert len(r.json()["data"]["recommendations"]) == 3

    def test_recommendations_excludes_admin_disabled(self, client: TestClient):
        cat = client.post("/categories", json={"name": "RecsHidden"})
        category_id = cat.json()["data"]["id"]
        base = {
            "seller_id": "seller-1",
            "description": "D",
            "price": 1.0,
            "stock": 1,
            "category_id": category_id,
        }
        seed = client.post("/products", json={**base, "title": "SeedVis"}).json()[
            "data"
        ]
        hidden = client.post("/products", json={**base, "title": "Hidden"}).json()[
            "data"
        ]
        client.patch(
            f"/products/{hidden['id']}/admin-enabled",
            json={"admin_enabled": False, "changed_by": "admin-1"},
        )

        r = client.get(f"/products/recommendations?ids={seed['id']}")
        assert r.status_code == 200
        ids = {p["id"] for p in r.json()["data"]["recommendations"]}
        assert hidden["id"] not in ids
