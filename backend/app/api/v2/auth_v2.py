from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, EmailStr
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.container import get_container
from app.core.database import get_db
from app.application.use_cases.auth_use_cases import (
    RegisterUseCase, RegisterInput,
    LoginUseCase, LoginInput,
)
from app.models import User as UserModel
from app.schemas.user import Token, UserCreate, UserResponse, TokenData


class LoginV2Request(BaseModel):
    email: EmailStr
    password: str

router = APIRouter()


@router.post("/register", response_model=Token, status_code=201,
             summary="Registro de usuario (v2)",
             description="Registra un nuevo usuario con validación mejorada y retorna tokens JWT",
             responses={
                 201: {"description": "Usuario creado exitosamente"},
                 400: {"description": "Datos inválidos o email ya registrado"},
             })
def register_v2(
    user_in: UserCreate,
    db: Session = Depends(get_db),
):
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


@router.post("/login", response_model=Token,
             summary="Inicio de sesión (v2)",
             description="Autentica usuario con email y contraseña usando casos de uso",
             responses={
                 200: {"description": "Login exitoso"},
                 401: {"description": "Credenciales inválidas"},
             })
def login_v2(
    body: LoginV2Request,
    db: Session = Depends(get_db),
):
    container = get_container(db)
    use_case = LoginUseCase(container.user_repository)
    try:
        result = use_case.execute(LoginInput(
            email=body.email,
            password=body.password,
        ))
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc))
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
