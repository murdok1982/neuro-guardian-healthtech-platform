from typing import Optional

from fastapi import Depends
from sqlalchemy.orm import Session

from app.application.commands.auth_commands import RegisterUserHandler
from app.application.commands.patient_commands import UpdatePatientLocationHandler
from app.application.queries.patient_queries import GetPatientByIdHandler, GetPatientsByCaregiverHandler
from app.application.use_cases.auth_use_cases import LoginUseCase, RegisterUseCase
from app.core.cqrs import CommandBus, QueryBus
from app.core.database import get_db
from app.core.event_store import EventStore
from app.domain.repositories.medication_repository import MedicationRepository
from app.domain.repositories.patient_repository import PatientRepository
from app.domain.repositories.user_repository import UserRepository
from app.infrastructure.repositories.sqlalchemy_user_repository import SQLAlchemyUserRepository
from app.infrastructure.repositories.sqlalchemy_patient_repository import SQLAlchemyPatientRepository
from app.infrastructure.repositories.sqlalchemy_medication_repository import SQLAlchemyMedicationRepository


class Container:

    def __init__(self) -> None:
        self._user_repository: Optional[UserRepository] = None
        self._patient_repository: Optional[PatientRepository] = None
        self._medication_repository: Optional[MedicationRepository] = None
        self._event_store: Optional[EventStore] = None
        self._command_bus: Optional[CommandBus] = None
        self._query_bus: Optional[QueryBus] = None

    def init_repositories(self, db: Session) -> None:
        self._user_repository = SQLAlchemyUserRepository(db)
        self._patient_repository = SQLAlchemyPatientRepository(db)
        self._medication_repository = SQLAlchemyMedicationRepository(db)
        self._event_store = EventStore(db)

    def init_buses(self) -> None:
        if self._command_bus is None:
            self._command_bus = CommandBus()

        if self._query_bus is None:
            self._query_bus = QueryBus()

    @property
    def user_repository(self) -> UserRepository:
        if self._user_repository is None:
            raise RuntimeError("Container no inicializado. Llama init_repositories primero.")
        return self._user_repository

    @property
    def patient_repository(self) -> PatientRepository:
        if self._patient_repository is None:
            raise RuntimeError("Container no inicializado.")
        return self._patient_repository

    @property
    def medication_repository(self) -> MedicationRepository:
        if self._medication_repository is None:
            raise RuntimeError("Container no inicializado.")
        return self._medication_repository

    @property
    def event_store(self) -> EventStore:
        if self._event_store is None:
            raise RuntimeError("Container no inicializado.")
        return self._event_store

    @property
    def command_bus(self) -> CommandBus:
        if self._command_bus is None:
            self.init_buses()
        return self._command_bus

    @property
    def query_bus(self) -> QueryBus:
        if self._query_bus is None:
            self.init_buses()
        return self._query_bus

    def login_use_case(self) -> LoginUseCase:
        return LoginUseCase(self.user_repository)

    def register_use_case(self) -> RegisterUseCase:
        return RegisterUseCase(self.user_repository)

    def register_user_handler(self) -> RegisterUserHandler:
        return RegisterUserHandler(self.user_repository)

    def update_location_handler(self) -> UpdatePatientLocationHandler:
        return UpdatePatientLocationHandler(self.patient_repository)

    def get_patient_by_id_handler(self) -> GetPatientByIdHandler:
        return GetPatientByIdHandler(self.patient_repository)

    def get_patients_by_caregiver_handler(self) -> GetPatientsByCaregiverHandler:
        return GetPatientsByCaregiverHandler(self.patient_repository)


_container: Optional[Container] = None


def get_container(db: Session = Depends(get_db)) -> Container:
    global _container
    if _container is None:
        _container = Container()
    _container.init_repositories(db)
    return _container
