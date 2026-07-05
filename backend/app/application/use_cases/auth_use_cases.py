from dataclasses import dataclass
from typing import Optional

from app.application.use_cases.base import UseCase
from app.core.security import create_access_token, create_refresh_token, verify_password, get_password_hash
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository


@dataclass
class LoginInput:
    email: str
    password: str


@dataclass
class LoginOutput:
    user: User
    access_token: str
    refresh_token: str


class LoginUseCase(UseCase[LoginInput, LoginOutput]):

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def execute(self, input_data: LoginInput) -> LoginOutput:
        user = self._user_repository.get_by_email(input_data.email)
        if user is None or not verify_password(input_data.password, user.hashed_password):
            raise ValueError("Credenciales inválidas")
        if not user.is_active:
            raise ValueError("Cuenta desactivada")

        token_data = {"sub": user.email, "id": str(user.id)}
        return LoginOutput(
            user=user,
            access_token=create_access_token(data=token_data),
            refresh_token=create_refresh_token(data=token_data),
        )


@dataclass
class RegisterInput:
    email: str
    password: str
    full_name: str
    is_caregiver: bool = False


@dataclass
class RegisterOutput:
    user: User
    access_token: str
    refresh_token: str


class RegisterUseCase(UseCase[RegisterInput, RegisterOutput]):

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def execute(self, input_data: RegisterInput) -> RegisterOutput:
        if self._user_repository.exists_by_email(input_data.email):
            raise ValueError("El email ya está registrado")

        user = User(
            email=input_data.email,
            full_name=input_data.full_name.strip(),
            hashed_password=get_password_hash(input_data.password),
            is_caregiver=input_data.is_caregiver,
        )
        saved = self._user_repository.save(user)
        token_data = {"sub": saved.email, "id": str(saved.id)}

        return RegisterOutput(
            user=saved,
            access_token=create_access_token(data=token_data),
            refresh_token=create_refresh_token(data=token_data),
        )
