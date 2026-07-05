import hashlib
import hmac
import json
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import httpx
from sqlalchemy.orm import Session

from app.models import WebhookModel

logger = logging.getLogger(__name__)


class WebhookService:

    def __init__(self, db: Session) -> None:
        self._db = db

    def create_webhook(
        self,
        user_id: str,
        url: str,
        secret: str,
        events: List[str],
    ) -> WebhookModel:
        webhook = WebhookModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            url=url,
            secret=secret,
            events=events,
            is_active=True,
            created_at=datetime.now(timezone.utc),
        )
        self._db.add(webhook)
        self._db.commit()
        return webhook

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

    async def dispatch(self, event_type: str, payload: Dict[str, Any]) -> None:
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
                await self._send(webhook, event_type, payload)
            except Exception as exc:
                logger.error(
                    "Webhook falló: webhook_id=%s url=%s event=%s error=%s",
                    webhook.id, webhook.url, event_type, exc,
                )

    async def _send(self, webhook: WebhookModel, event_type: str, payload: Dict[str, Any]) -> None:
        body = json.dumps({
            "event": event_type,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "data": payload,
        }, default=str)

        signature = hmac.new(
            webhook.secret.encode("utf-8"),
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
