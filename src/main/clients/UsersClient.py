import os

import httpx
from loguru import logger

USERS_SERVICE_URL = os.getenv("USERS_SERVICE_URL", "").rstrip("/")
USERS_TIMEOUT_SECONDS = float(os.getenv("USERS_TIMEOUT_SECONDS", "2.0"))


class UsersClient:
    """Best-effort client to resolve username -> UUID against the users service.

    Catalog stores sellers as usernames (legacy), but downstream consumers
    (notifications) identify users by UUID (matches the JWT `sub` claim that
    the api-gateway forwards as X-User-Id). We resolve the UUID before
    dispatching notifications so the recipient lookup matches.

    All methods swallow exceptions and return None on failure: the caller
    decides whether to fall back to the username or skip the dispatch.
    """

    def get_user_uuid(self, username: str) -> str | None:
        if not USERS_SERVICE_URL:
            logger.warning(
                f"USERS_SERVICE_URL not configured; "
                f"cannot resolve UUID for username={username}"
            )
            return None
        if not username:
            return None

        url = f"{USERS_SERVICE_URL}/profiles/{username}"
        try:
            with httpx.Client(timeout=USERS_TIMEOUT_SECONDS) as client:
                response = client.get(url)
                if response.status_code == 404:
                    logger.warning(f"User '{username}' not found in users service")
                    return None
                if response.status_code >= 400:
                    logger.warning(
                        f"Users service returned {response.status_code} "
                        f"resolving username={username} body={response.text[:200]}"
                    )
                    return None
                data = response.json()
                user_id = data.get("id")
                if not user_id:
                    logger.warning(
                        f"Users service response missing 'id' for username={username}"
                    )
                    return None
                return str(user_id)
        except Exception as exc:
            logger.warning(
                f"Users service call failed for username={username} err={exc}"
            )
            return None
