from dataclasses import dataclass

from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.domain.value_objects.email import Email
from app.domain.value_objects.password import Password
from app.core.security import get_password_hash


@dataclass
class RegisterUserRequest:
    email: str
    password: str
    full_name: str
    is_caregiver: bool = False


@dataclass
class RegisterUserResponse:
    user: User


class RegisterUserUseCase:

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def execute(self, request: RegisterUserRequest) -> RegisterUserResponse:
        Email(request.email)
        Password(request.password)

        if self._user_repository.exists_by_email(request.email):
            raise ValueError("El email ya está registrado")

        user = User(
            email=request.email,
            full_name=request.full_name.strip(),
            hashed_password=get_password_hash(request.password),
            is_caregiver=request.is_caregiver,
        )
        saved = self._user_repository.save(user)
        return RegisterUserResponse(user=saved)
