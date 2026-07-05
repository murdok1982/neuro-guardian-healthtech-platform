import hashlib
import secrets
import uuid
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import ApiKeyModel


def _hash_api_key(key: str) -> str:
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


class ApiKeyService:

    def __init__(self, db: Session) -> None:
        self._db = db

    def create_api_key(
        self,
        user_id: str,
        name: str,
        scopes: Optional[List[str]] = None,
        expires_at: Optional[datetime] = None,
    ) -> tuple[str, ApiKeyModel]:
        raw_key = f"ng_{secrets.token_urlsafe(32)}"
        key_hash = _hash_api_key(raw_key)

        api_key = ApiKeyModel(
            id=str(uuid.uuid4()),
            user_id=user_id,
            key_hash=key_hash,
            name=name,
            scopes=scopes or [],
            is_active=True,
            expires_at=expires_at,
            created_at=datetime.now(timezone.utc),
        )
        self._db.add(api_key)
        self._db.commit()

        return raw_key, api_key

    def get_user_api_keys(self, user_id: str) -> List[ApiKeyModel]:
        return (
            self._db.query(ApiKeyModel)
            .filter(ApiKeyModel.user_id == user_id)
            .all()
        )

    def delete_api_key(self, key_id: str, user_id: str) -> bool:
        api_key = (
            self._db.query(ApiKeyModel)
            .filter(
                ApiKeyModel.id == key_id,
                ApiKeyModel.user_id == user_id,
            )
            .first()
        )
        if api_key is None:
            return False
        self._db.delete(api_key)
        self._db.commit()
        return True

    def validate_key(self, raw_key: str) -> Optional[ApiKeyModel]:
        key_hash = _hash_api_key(raw_key)
        api_key = (
            self._db.query(ApiKeyModel)
            .filter(
                ApiKeyModel.key_hash == key_hash,
                ApiKeyModel.is_active == True,
            )
            .first()
        )
        if api_key is None:
            return None
        if api_key.expires_at and api_key.expires_at < datetime.now(timezone.utc):
            return None
        return api_key


async def get_api_key_from_header(request: Request) -> Optional[str]:
    api_key = request.headers.get("X-API-Key")
    return api_key


async def verify_api_key_or_jwt(
    request: Request,
    db: Session = Depends(get_db),
) -> bool:
    api_key = await get_api_key_from_header(request)
    if api_key:
        service = ApiKeyService(db)
        key_obj = service.validate_key(api_key)
        if key_obj is not None:
            return True
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API Key inválida o expirada",
        )
    return False
