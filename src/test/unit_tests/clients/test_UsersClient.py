import importlib
from unittest.mock import MagicMock, patch

import httpx


def _reload_client_module():
    """Force the module to re-read env vars after monkeypatching."""
    import src.main.clients.UsersClient as module

    return importlib.reload(module)


class TestUsersClient:
    def test_returns_none_when_url_not_configured(self, monkeypatch):
        monkeypatch.setenv("USERS_SERVICE_URL", "")
        module = _reload_client_module()
        client = module.UsersClient()

        with patch("httpx.Client") as mock_client_cls:
            result = client.get_user_uuid("victorhogar7adc")

        assert result is None
        mock_client_cls.assert_not_called()

    def test_returns_none_when_username_empty(self, monkeypatch):
        monkeypatch.setenv("USERS_SERVICE_URL", "http://users:8080")
        module = _reload_client_module()
        client = module.UsersClient()

        with patch("httpx.Client") as mock_client_cls:
            result = client.get_user_uuid("")

        assert result is None
        mock_client_cls.assert_not_called()

    def test_returns_uuid_on_success(self, monkeypatch):
        monkeypatch.setenv("USERS_SERVICE_URL", "http://users:8080")
        module = _reload_client_module()
        client = module.UsersClient()

        mock_response = MagicMock(
            status_code=200,
            text="{}",
        )
        mock_response.json.return_value = {
            "id": "1a5042e8-5398-408d-a867-76a78d2f5859",
            "username": "victorhogar7adc",
            "full_name": "Victor",
        }
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.get = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            result = client.get_user_uuid("victorhogar7adc")

        assert result == "1a5042e8-5398-408d-a867-76a78d2f5859"
        mock_http.get.assert_called_once_with("http://users:8080/profiles/victorhogar7adc")

    def test_returns_none_on_404(self, monkeypatch):
        monkeypatch.setenv("USERS_SERVICE_URL", "http://users:8080")
        module = _reload_client_module()
        client = module.UsersClient()

        mock_response = MagicMock(status_code=404, text="Not Found")
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.get = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            result = client.get_user_uuid("nonexistent")

        assert result is None

    def test_returns_none_on_5xx(self, monkeypatch):
        monkeypatch.setenv("USERS_SERVICE_URL", "http://users:8080")
        module = _reload_client_module()
        client = module.UsersClient()

        mock_response = MagicMock(status_code=500, text="boom")
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.get = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            result = client.get_user_uuid("victorhogar7adc")

        assert result is None

    def test_returns_none_when_id_missing_in_response(self, monkeypatch):
        monkeypatch.setenv("USERS_SERVICE_URL", "http://users:8080")
        module = _reload_client_module()
        client = module.UsersClient()

        mock_response = MagicMock(status_code=200, text="{}")
        mock_response.json.return_value = {
            "username": "victorhogar7adc",
            "full_name": "Victor",
            # missing "id"
        }
        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.get = MagicMock(return_value=mock_response)

        with patch("httpx.Client", return_value=mock_http):
            result = client.get_user_uuid("victorhogar7adc")

        assert result is None

    def test_returns_none_when_httpx_raises(self, monkeypatch):
        monkeypatch.setenv("USERS_SERVICE_URL", "http://users:8080")
        module = _reload_client_module()
        client = module.UsersClient()

        mock_http = MagicMock()
        mock_http.__enter__.return_value = mock_http
        mock_http.__exit__.return_value = None
        mock_http.get = MagicMock(side_effect=httpx.ConnectError("dns down"))

        with patch("httpx.Client", return_value=mock_http):
            result = client.get_user_uuid("victorhogar7adc")

        assert result is None
