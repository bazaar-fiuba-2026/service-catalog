import os
import uuid

import httpx
from loguru import logger

NOTIFICATIONS_SERVICE_URL = os.getenv("NOTIFICATIONS_SERVICE_URL", "").rstrip("/")
NOTIFICATIONS_INTERNAL_API_KEY = os.getenv("NOTIFICATIONS_INTERNAL_API_KEY", "")
NOTIFICATIONS_TIMEOUT_SECONDS = float(os.getenv("NOTIFICATIONS_TIMEOUT_SECONDS", "2.0"))


class NotificationsClient:
    """Fire-and-forget client to dispatch stock-update events.

    All methods swallow exceptions so a failure in the notifications
    service never breaks the stock-change flow. The push is best-effort.
    """

    def notify_stock_update(
        self,
        product_id: str,
        product_title: str | None,
        seller_id: str,
        current_stock: int,
        threshold: int | None = None,
    ) -> None:
        if not NOTIFICATIONS_SERVICE_URL:
            logger.warning(
                f"NOTIFICATIONS_SERVICE_URL not configured; "
                f"skipping stock notification product_id={product_id} stock={current_stock}"
            )
            return

        # One idempotency key per state-change event, so reintentos del mismo
        # request no duplican y dos cambios distintos sí disparan dos eventos.
        idempotency_key = f"stock-{product_id}-{uuid.uuid4()}"
        url = f"{NOTIFICATIONS_SERVICE_URL}/internal/notifications/stock-update"
        headers = {
            "Content-Type": "application/json",
            "X-Idempotency-Key": idempotency_key,
        }
        if NOTIFICATIONS_INTERNAL_API_KEY:
            headers["X-Internal-Api-Key"] = NOTIFICATIONS_INTERNAL_API_KEY

        payload = {
            "product_id": str(product_id),
            "product_title": product_title,
            "seller_id": str(seller_id),
            "current_stock": current_stock,
        }
        if threshold is not None:
            payload["threshold"] = threshold

        try:
            with httpx.Client(timeout=NOTIFICATIONS_TIMEOUT_SECONDS) as client:
                response = client.post(url, json=payload, headers=headers)
                if response.status_code >= 400:
                    logger.warning(
                        f"Notifications service returned {response.status_code} "
                        f"for product_id={product_id} body={response.text[:300]}"
                    )
                else:
                    logger.info(
                        f"Stock-update notification dispatched product_id={product_id} "
                        f"current_stock={current_stock}"
                    )
        except Exception as exc:
            logger.warning(
                f"Notifications dispatch failed product_id={product_id} err={exc}"
            )
