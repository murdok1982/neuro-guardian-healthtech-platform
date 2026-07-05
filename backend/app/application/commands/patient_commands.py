from dataclasses import dataclass

from app.application.commands.base import Command, CommandHandler
from app.domain.entities.patient import Patient
from app.domain.repositories.patient_repository import PatientRepository


@dataclass
class UpdatePatientLocationCommand(Command):
    patient_id: str
    lat: float
    lng: float
    status: str = "OK"


@dataclass
class UpdatePatientLocationResult:
    patient_id: str


class UpdatePatientLocationHandler(CommandHandler[UpdatePatientLocationCommand, UpdatePatientLocationResult]):

    def __init__(self, patient_repository: PatientRepository) -> None:
        self._patient_repository = patient_repository

    def handle(self, command: UpdatePatientLocationCommand) -> UpdatePatientLocationResult:
        patient = self._patient_repository.get_by_id(command.patient_id)
        if patient is None:
            raise ValueError("Paciente no encontrado")

        patient.last_known_lat = command.lat
        patient.last_known_lng = command.lng
        patient.last_known_status = command.status
        self._patient_repository.update(patient)

        return UpdatePatientLocationResult(patient_id=command.patient_id)
