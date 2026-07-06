from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.core.webhooks import WebhookService
from app.models import User as UserModel

router = APIRouter()


class WebhookCreate(BaseModel):
    url: str = Field(min_length=5, max_length=512)
    secret: str = Field(min_length=16, max_length=128)
    events: List[str] = Field(min_length=1)


class WebhookResponse(BaseModel):
    id: str
    url: str
    events: List[str]
    secret: str
    is_active: bool
    created_at: str


@router.post("/", response_model=WebhookResponse, status_code=201,
             summary="Crear webhook",
             description="Crea un nuevo webhook para recibir eventos en tiempo real")
def create_webhook(
    data: WebhookCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    service = WebhookService(db)
    try:
        webhook, raw_secret = service.create_webhook(
            user_id=str(current_user.id),
            url=data.url,
            secret=data.secret,
            events=data.events,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return WebhookResponse(
        id=webhook.id,
        url=webhook.url,
        secret=raw_secret,
        events=webhook.events,
        is_active=webhook.is_active,
        created_at=webhook.created_at.isoformat(),
    )


@router.get("/", response_model=List[WebhookResponse],
            summary="Listar webhooks",
            description="Obtiene todos los webhooks del usuario autenticado")
def list_webhooks(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    service = WebhookService(db)
    webhooks = service.get_user_webhooks(str(current_user.id))
    return [
        WebhookResponse(
            id=w.id,
            url=w.url,
            secret=w.secret,
            events=w.events,
            is_active=w.is_active,
            created_at=w.created_at.isoformat(),
        )
        for w in webhooks
    ]


@router.delete("/{webhook_id}", status_code=204,
               summary="Eliminar webhook",
               description="Elimina un webhook existente")
def delete_webhook(
    webhook_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    service = WebhookService(db)
    deleted = service.delete_webhook(webhook_id, str(current_user.id))
    if not deleted:
        raise HTTPException(status_code=404, detail="Webhook no encontrado")
