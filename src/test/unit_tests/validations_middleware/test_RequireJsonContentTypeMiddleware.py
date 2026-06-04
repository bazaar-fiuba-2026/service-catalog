import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.main.validations_middleware.RequireJsonContentTypeMiddleware import (
    RequireJsonContentTypeMiddleware,
)


@pytest.fixture
def client():
    app = FastAPI()
    app.add_middleware(RequireJsonContentTypeMiddleware)

    @app.post("/items")
    def create_item():
        return {"ok": True}

    @app.patch("/products/1/image")
    def upload_image():
        return {"ok": True}

    return TestClient(app)


class TestRequireJsonContentTypeMiddleware:
    def test_post_without_json_content_type_returns_400(self, client):
        response = client.post("/items", data="not json")
        assert response.status_code == 400
        assert response.headers["content-type"].startswith("application/problem+json")

    def test_post_with_json_content_type_passes(self, client):
        response = client.post("/items", json={"a": 1})
        assert response.status_code == 200

    def test_multipart_route_skips_check(self, client):
        response = client.patch(
            "/products/1/image",
            files={"files": ("a.jpg", b"bytes", "image/jpeg")},
        )
        assert response.status_code == 200

    def test_get_skips_check(self, client):
        app = FastAPI()
        app.add_middleware(RequireJsonContentTypeMiddleware)

        @app.get("/health")
        def health():
            return {"ok": True}

        response = TestClient(app).get("/health")
        assert response.status_code == 200
