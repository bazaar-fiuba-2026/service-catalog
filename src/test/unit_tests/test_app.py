import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    from src.main.app import app

    return TestClient(app)


class TestApp:
    def test_health_check(self, client):
        response = client.get("/catalog/health-check")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_validation_error_returns_problem_json(self, client):
        response = client.post(
            "/products",
            json={"seller_id": "s", "title": "T", "description": "D", "price": "bad"},
        )
        assert response.status_code == 400
        assert response.headers["content-type"].startswith("application/problem+json")

    def test_post_without_json_content_type(self, client):
        response = client.post(
            "/products",
            content="not-json",
            headers={"content-type": "text/plain"},
        )
        assert response.status_code == 400
