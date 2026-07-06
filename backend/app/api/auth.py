import logging
import uuid
from datetime import datetime, timezone

import jwt
from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from jwt import PyJWTError
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.application.use_cases.auth_use_cases import (
    LoginUseCase, LoginInput,
    RegisterUseCase, RegisterInput,
)
from app.core.config import settings
from app.core.container import get_container
from app.core.database import get_db
from app.core.limiter import limiter
from app.core.security import (
    create_access_token,
    create_refresh_token,
)
from app.models import RevokedRefreshToken, User as DBUser
from app.schemas.user import RefreshRequest, Token, UserCreate, UserResponse

logger = logging.getLogger(__name__)

router = APIRouter()

_INVALID_CREDENTIALS_ERROR = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Correo electrónico o contraseña incorrectos",
    headers={"WWW-Authenticate": "Bearer"},
)

_INACTIVE_ACCOUNT_ERROR = HTTPException(
    status_code=status.HTTP_403_FORBIDDEN,
    detail="Tu cuenta está desactivada. Contacta con soporte.",
)

_INVALID_REFRESH_ERROR = HTTPException(
    status_code=status.HTTP_401_UNAUTHORIZED,
    detail="Refresh token inválido o expirado",
    headers={"WWW-Authenticate": "Bearer"},
)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


def _build_token_response_from_use_case(result) -> Token:
    return Token(
        access_token=result.access_token,
        refresh_token=result.refresh_token,
        token_type="bearer",
        user=UserResponse(
            id=str(result.user.id),
            email=result.user.email,
            full_name=result.user.full_name,
            is_caregiver=result.user.is_caregiver,
        ),
    )


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
@limiter.limit("5/minute")
def register(request: Request, user_in: UserCreate, db: Session = Depends(get_db)):
    container = get_container(db)
    use_case = RegisterUseCase(container.user_repository)
    try:
        result = use_case.execute(RegisterInput(
            email=user_in.email,
            password=user_in.password,
            full_name=user_in.full_name,
            is_caregiver=user_in.is_caregiver,
        ))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return _build_token_response_from_use_case(result)


@router.post("/login", response_model=Token)
@limiter.limit("5/minute")
def login_for_access_token(
    request: Request,
    db: Session = Depends(get_db),
    form_data: OAuth2PasswordRequestForm = Depends(),
):
    container = get_container(db)
    use_case = LoginUseCase(container.user_repository)
    try:
        result = use_case.execute(LoginInput(email=form_data.username, password=form_data.password))
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    return _build_token_response_from_use_case(result)


@router.post("/login/json", response_model=Token)
@limiter.limit("5/minute")
def login_json(request: Request, body: LoginRequest, db: Session = Depends(get_db)):
    container = get_container(db)
    use_case = LoginUseCase(container.user_repository)
    try:
        result = use_case.execute(LoginInput(email=body.email, password=body.password))
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
    return _build_token_response_from_use_case(result)


@router.post("/refresh", response_model=Token)
@limiter.limit("5/minute")
def refresh_tokens(
    request: Request,
    body: RefreshRequest,
    db: Session = Depends(get_db),
):
    try:
        payload = jwt.decode(
            body.refresh_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        token_type: str = payload.get("type")
        email: str = payload.get("sub")
        jti: str = payload.get("jti", "")
        if token_type != "refresh" or email is None or not jti:
            raise _INVALID_REFRESH_ERROR
    except PyJWTError:
        raise _INVALID_REFRESH_ERROR

    user = db.query(DBUser).filter(DBUser.email == email).first()
    if user is None or not user.is_active:
        raise _INVALID_REFRESH_ERROR

    user_id = str(user.id)

    revoked_all = db.query(RevokedRefreshToken).filter(
        RevokedRefreshToken.user_id == user_id,
        RevokedRefreshToken.jti == f"revoke_all_{user_id}",
    ).first()
    if revoked_all:
        raise _INVALID_REFRESH_ERROR

    existing = db.query(RevokedRefreshToken).filter(
        RevokedRefreshToken.jti == jti,
        RevokedRefreshToken.user_id == user_id,
    ).first()
    if existing:
        revoked_all = RevokedRefreshToken(
            id=str(uuid.uuid4()),
            jti=f"revoke_all_{user_id}",
            user_id=user_id,
            revoked_at=datetime.now(timezone.utc),
        )
        db.add(revoked_all)
        db.commit()
        raise _INVALID_REFRESH_ERROR

    used = RevokedRefreshToken(
        id=str(uuid.uuid4()),
        jti=jti,
        user_id=user_id,
        revoked_at=datetime.now(timezone.utc),
    )
    db.add(used)
    db.commit()

    token_data = {"sub": user.email, "id": str(user.id)}
    return Token(
        access_token=create_access_token(data=token_data),
        refresh_token=create_refresh_token(data=token_data),
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )
