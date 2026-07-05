from dataclasses import dataclass

from app.domain.entities.patient import Patient
from app.domain.repositories.patient_repository import PatientRepository
from app.core.event_store import EventStore


@dataclass
class TriggerSOSRequest:
    patient_id: str


@dataclass
class TriggerSOSResponse:
    patient: Patient


class TriggerSOSUseCase:

    def __init__(
        self,
        patient_repository: PatientRepository,
        event_store: EventStore,
    ) -> None:
        self._patient_repository = patient_repository
        self._event_store = event_store

    def execute(self, request: TriggerSOSRequest) -> TriggerSOSResponse:
        patient = self._patient_repository.get_by_id(request.patient_id)
        if patient is None:
            raise ValueError("Paciente no encontrado")
        if patient.last_known_status == "SOS":
            raise ValueError("Ya hay una alerta SOS activa")

        patient.last_known_status = "SOS"
        updated = self._patient_repository.update(patient)

        self._event_store.append(
            aggregate_type="Patient",
            aggregate_id=patient.id,
            event_type="SOSActivated",
            data={"patient_id": patient.id, "previous_status": patient.last_known_status},
        )

        return TriggerSOSResponse(patient=updated)
