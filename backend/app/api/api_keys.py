from typing import List, Optional
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.api_key_auth import ApiKeyService
from app.core.database import get_db
from app.models import User as UserModel

router = APIRouter()


class ApiKeyCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    scopes: List[str] = Field(default_factory=list)


class ApiKeyCreatedResponse(BaseModel):
    id: str
    name: str
    raw_key: str
    scopes: List[str]
    expires_at: Optional[str] = None
    created_at: str


class ApiKeyResponse(BaseModel):
    id: str
    name: str
    scopes: List[str]
    is_active: bool
    created_at: str


@router.post("/", response_model=ApiKeyCreatedResponse, status_code=201,
             summary="Crear API Key",
             description="Crea una nueva API Key para autenticación máquina-a-máquina")
def create_api_key(
    data: ApiKeyCreate,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    service = ApiKeyService(db)
    raw_key, api_key = service.create_api_key(
        user_id=str(current_user.id),
        name=data.name,
        scopes=data.scopes,
    )
    return ApiKeyCreatedResponse(
        id=api_key.id,
        name=api_key.name,
        raw_key=raw_key,
        scopes=api_key.scopes,
        created_at=api_key.created_at.isoformat(),
    )


@router.get("/", response_model=List[ApiKeyResponse],
            summary="Listar API Keys",
            description="Obtiene todas las API Keys del usuario autenticado")
def list_api_keys(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    service = ApiKeyService(db)
    keys = service.get_user_api_keys(str(current_user.id))
    return [
        ApiKeyResponse(
            id=k.id,
            name=k.name,
            scopes=k.scopes,
            is_active=k.is_active,
            created_at=k.created_at.isoformat(),
        )
        for k in keys
    ]


@router.delete("/{key_id}", status_code=204,
               summary="Eliminar API Key",
               description="Elimina una API Key existente")
def delete_api_key(
    key_id: str,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    service = ApiKeyService(db)
    deleted = service.delete_api_key(key_id, str(current_user.id))
    if not deleted:
        raise HTTPException(status_code=404, detail="API Key no encontrada")
