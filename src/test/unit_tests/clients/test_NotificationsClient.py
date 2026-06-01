import importlib
from unittest.mock import MagicMock, patch

import httpx


def _reload_client_module():
    """Force the module to re-read env vars after monkeypatching."""
    import src.main.clients.NotificationsClient as module

    return importlib.reload(module)


class TestNotificationsClient:
    def test_skips_when_url_not_configured(self, monkeypatch):
        monkeypatch.setenv("NOTIFICATIONS_SERVICE_URL", "")
        module = _reload_client_module()
        client = module.NotificationsClient()

        with patch("httpx.Client") as mock_client_cls:
            client.notify_stock_update(
                product_id="7",
                product_title="X",
                seller_id="s",
                current_stock=3,
                threshold=5,
            )

        mock_client_cls.assert_not_called()

    def test_posts_payload_and_headers(self, monkeypatch):
        monkeypatch.setenv("NOTIFICATIONS_SERVICE_URL", "http://notifications:8080")
        monkeypatch.setenv("NOTIFICATIONS_INTERNAL_API_KEY", "secret-key")
        module = _reload_client_module()
        client = module.NotificationsClient()

        mock_response = MagicMock(status_code=202, text="{}")
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.post = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            client.notify_stock_update(
                product_id="7",
                product_title="Camiseta",
                seller_id="seller-x",
                current_stock=3,
                threshold=5,
            )

        mock_http.post.assert_called_once()
        call = mock_http.post.call_args
        assert call.args[0].endswith("/internal/notifications/stock-update")
        body = call.kwargs["json"]
        assert body["product_id"] == "7"
        assert body["product_title"] == "Camiseta"
        assert body["seller_id"] == "seller-x"
        assert body["current_stock"] == 3
        assert body["threshold"] == 5
        headers = call.kwargs["headers"]
        assert headers["X-Internal-Api-Key"] == "secret-key"
        assert headers["X-Idempotency-Key"].startswith("stock-7-")
        assert headers["Content-Type"] == "application/json"

    def test_omits_threshold_when_none(self, monkeypatch):
        monkeypatch.setenv("NOTIFICATIONS_SERVICE_URL", "http://notifications:8080")
        module = _reload_client_module()
        client = module.NotificationsClient()

        mock_response = MagicMock(status_code=202, text="")
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.post = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            client.notify_stock_update(
                product_id="7",
                product_title="X",
                seller_id="s",
                current_stock=2,
                threshold=None,
            )

        body = mock_http.post.call_args.kwargs["json"]
        assert "threshold" not in body

    def test_omits_api_key_header_when_not_set(self, monkeypatch):
        monkeypatch.setenv("NOTIFICATIONS_SERVICE_URL", "http://notifications:8080")
        monkeypatch.setenv("NOTIFICATIONS_INTERNAL_API_KEY", "")
        module = _reload_client_module()
        client = module.NotificationsClient()

        mock_response = MagicMock(status_code=202, text="")
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.post = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            client.notify_stock_update(
                product_id="7",
                product_title="X",
                seller_id="s",
                current_stock=2,
            )

        headers = mock_http.post.call_args.kwargs["headers"]
        assert "X-Internal-Api-Key" not in headers

    def test_swallows_network_errors(self, monkeypatch):
        monkeypatch.setenv("NOTIFICATIONS_SERVICE_URL", "http://notifications:8080")
        module = _reload_client_module()
        client = module.NotificationsClient()

        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.post = MagicMock(side_effect=httpx.ConnectError("boom"))

        with patch("httpx.Client", return_value=mock_http):
            # Must not raise
            client.notify_stock_update(
                product_id="7", product_title="X", seller_id="s", current_stock=2
            )

    def test_swallows_http_4xx_5xx(self, monkeypatch):
        monkeypatch.setenv("NOTIFICATIONS_SERVICE_URL", "http://notifications:8080")
        module = _reload_client_module()
        client = module.NotificationsClient()

        mock_response = MagicMock(status_code=500, text="boom")
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.post = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            client.notify_stock_update(
                product_id="7", product_title="X", seller_id="s", current_stock=2
            )
