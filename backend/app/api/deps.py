import uuid
from typing import Optional

import jwt
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jwt import PyJWTError
from sqlalchemy.orm import Session

from app.core.api_key_auth import ApiKeyService, get_api_key_from_header
from app.core.config import settings
from app.core.database import get_db
from app.models import Patient, User
from app.schemas.user import TokenData

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login", auto_error=False)


def get_current_user(
    request: Request,
    token: Optional[str] = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="No se pudieron validar las credenciales",
        headers={"WWW-Authenticate": "Bearer"},
    )

    # Try API Key first
    api_key = request.headers.get("X-API-Key")
    if api_key:
        key_service = ApiKeyService(db)
        key_obj = key_service.validate_key(api_key)
        if key_obj is not None:
            user = db.query(User).filter(User.id == key_obj.user_id).first()
            if user is not None and user.is_active:
                return user
        raise credentials_exception

    # Fall back to JWT
    if token is None:
        raise credentials_exception

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
            options={"require": ["sub", "id", "type"]},
        )
        token_type = payload.get("type")
        if token_type != "access":
            raise credentials_exception
        email: str = payload.get("sub")
        user_id: str = payload.get("id")
        if email is None or user_id is None:
            raise credentials_exception
        token_data = TokenData(id=user_id, email=email, type=token_type)
    except PyJWTError:
        raise credentials_exception

    user = db.query(User).filter(User.email == token_data.email).first()
    if user is None:
        raise credentials_exception
    return user


def get_current_active_user(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_active:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Usuario inactivo")
    return current_user


def require_caregiver(
    current_user: User = Depends(get_current_active_user),
) -> User:
    if not current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción requiere permisos de cuidador",
        )
    return current_user


def require_patient(
    current_user: User = Depends(get_current_active_user),
) -> User:
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción requiere permisos de paciente",
        )
    return current_user


def get_current_patient_profile(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db),
) -> Patient:
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Perfil de paciente no encontrado",
        )
    return patient


def verify_patient_access(
    patient: Patient,
    current_user: User,
) -> Patient:
    is_own = str(patient.user_id) == str(current_user.id)
    is_caregiver = str(patient.caregiver_id) == str(current_user.id)
    if not (is_own or is_caregiver):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para acceder a los datos de este paciente",
        )
    return patient
