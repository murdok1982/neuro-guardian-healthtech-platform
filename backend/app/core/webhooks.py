import hashlib
import hmac
import ipaddress
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse

import httpx
from sqlalchemy.orm import Session

from app.models import WebhookModel

logger = logging.getLogger(__name__)


def _is_safe_url(url: str) -> bool:
    parsed = urlparse(url)
    host = parsed.hostname or ""
    try:
        ip = ipaddress.ip_address(host)
        if ip.is_private or ip.is_loopback or ip.is_link_local:
            return False
        return True
    except ValueError:
        pass
    if host in ("localhost", "127.0.0.1", "::1"):
        return False
    return True


class WebhookService:

    def __init__(self, db: Session) -> None:
        self._db = db

    def create_webhook(
        self,
        user_id: str,
        url: str,
        secret: str,
        events: List[str],
    ) -> tuple[WebhookModel, str]:
        if not _is_safe_url(url):
            raise ValueError(f"URL de webhook no segura: {url}")
        secret_hash = hashlib.sha256(secret.encode("utf-8")).hexdigest()
        webhook = WebhookModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            url=url,
            secret=secret_hash,
            events=events,
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )
        self._db.add(webhook)
        self._db.commit()
        return webhook, secret

    def get_user_webhooks(self, user_id: str) -> List[WebhookModel]:
        return (
            self._db.query(WebhookModel)
            .filter(WebhookModel.user_id == user_id, WebhookModel.is_active == True)
            .all()
        )

    def delete_webhook(self, webhook_id: str, user_id: str) -> bool:
        webhook = (
            self._db.query(WebhookModel)
            .filter(
                WebhookModel.id == webhook_id,
                WebhookModel.user_id == user_id,
            )
            .first()
        )
        if webhook is None:
            return False
        self._db.delete(webhook)
        self._db.commit()
        return True

    async def dispatch(self, event_type: str, payload: Dict[str, Any], raw_secret: Optional[str] = None) -> None:
        webhooks = (
            self._db.query(WebhookModel)
            .filter(
                WebhookModel.is_active == True,
                WebhookModel.events.contains(event_type),
            )
            .all()
        )
        for webhook in webhooks:
            try:
                await self._send(webhook, event_type, payload, raw_secret)
            except Exception as exc:
                logger.error(
                    "Webhook falló: webhook_id=%s url=%s event=%s error=%s",
                    webhook.id, webhook.url, event_type, exc,
                )

    async def _send(self, webhook: WebhookModel, event_type: str, payload: Dict[str, Any], raw_secret: Optional[str] = None) -> None:
        if not _is_safe_url(webhook.url):
            logger.error("URL de webhook no segura, omitiendo: webhook_id=%s url=%s", webhook.id, webhook.url)
            return
        body = json.dumps({
            "event": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": payload,
        }, default=str)

        secret_for_hmac = raw_secret if raw_secret is not None else webhook.secret
        signature = hmac.new(
            secret_for_hmac.encode("utf-8"),
            body.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

        headers = {
            "Content-Type": "application/json",
            "X-Webhook-Signature": signature,
            "X-Webhook-Event": event_type,
        }

        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(webhook.url, content=body, headers=headers)
            resp.raise_for_status()
