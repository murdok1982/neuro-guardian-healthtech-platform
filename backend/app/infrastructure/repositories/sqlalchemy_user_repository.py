from typing import Optional

from sqlalchemy.orm import Session

from app.domain.entities.user import User
from app.domain.repositories.user_repository import UserRepository
from app.models import User as UserModel


class SQLAlchemyUserRepository(UserRepository):

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, user_id: str) -> Optional[User]:
        db_user = self._db.query(UserModel).filter(UserModel.id == user_id).first()
        if db_user is None:
            return None
        return self._to_domain(db_user)

    def get_by_email(self, email: str) -> Optional[User]:
        db_user = self._db.query(UserModel).filter(UserModel.email == email).first()
        if db_user is None:
            return None
        return self._to_domain(db_user)

    def save(self, user: User) -> User:
        db_user = UserModel(
            id=user.id,
            email=user.email,
            hashed_password=user.hashed_password,
            full_name=user.full_name,
            is_caregiver=user.is_caregiver,
            is_active=user.is_active,
            device_token=user.device_token,
            phone_number=user.phone_number,
        )
        self._db.add(db_user)
        self._db.commit()
        self._db.refresh(db_user)
        return self._to_domain(db_user)

    def update(self, user: User) -> User:
        db_user = self._db.query(UserModel).filter(UserModel.id == user.id).first()
        if db_user is None:
            raise ValueError(f"Usuario {user.id} no encontrado")
        db_user.full_name = user.full_name
        db_user.is_active = user.is_active
        db_user.device_token = user.device_token
        db_user.phone_number = user.phone_number
        self._db.commit()
        return self._to_domain(db_user)

    def exists_by_email(self, email: str) -> bool:
        return self._db.query(UserModel).filter(UserModel.email == email).first() is not None

    @staticmethod
    def _to_domain(db_user: UserModel) -> User:
        return User(
            id=db_user.id,
            email=db_user.email,
            hashed_password=db_user.hashed_password,
            full_name=db_user.full_name,
            is_caregiver=db_user.is_caregiver,
            is_active=db_user.is_active,
            device_token=db_user.device_token,
            phone_number=db_user.phone_number,
        )
