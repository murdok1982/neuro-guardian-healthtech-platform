from dataclasses import dataclass

from app.application.commands.base import Command, CommandHandler
from app.core.security import create_access_token, create_refresh_token, get_password_hash
from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository


@dataclass
class RegisterUserCommand(Command):
    email: str
    password: str
    full_name: str
    is_caregiver: bool = False


@dataclass
class RegisterUserResult:
    user_id: str
    access_token: str
    refresh_token: str


class RegisterUserHandler(CommandHandler[RegisterUserCommand, RegisterUserResult]):

    def __init__(self, user_repository: UserRepository) -> None:
        self._user_repository = user_repository

    def handle(self, command: RegisterUserCommand) -> RegisterUserResult:
        if self._user_repository.exists_by_email(command.email):
            raise ValueError("El email ya está registrado")

        user = User(
            email=command.email,
            full_name=command.full_name.strip(),
            hashed_password=get_password_hash(command.password),
            is_caregiver=command.is_caregiver,
        )
        saved = self._user_repository.save(user)
        token_data = {"sub": saved.email, "id": str(saved.id)}

        return RegisterUserResult(
            user_id=str(saved.id),
            access_token=create_access_token(data=token_data),
            refresh_token=create_refresh_token(data=token_data),
        )
