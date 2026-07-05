from dataclasses import dataclass
from typing import Optional

from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.core.security import verify_password


@dataclass
class AuthenticateUserRequest:
    email: str
    password: str


@dataclass
class AuthenticateUserResponse:
    user: User


class AuthenticateUserUseCase:

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def execute(self, request: AuthenticateUserRequest) -> AuthenticateUserResponse:
        user = self._user_repository.get_by_email(request.email)
        if user is None:
            raise ValueError("Credenciales inválidas")
        if not user.is_active:
            raise ValueError("Cuenta desactivada")
        if not verify_password(request.password, user.hashed_password):
            raise ValueError("Credenciales inválidas")
        return AuthenticateUserResponse(user=user)
