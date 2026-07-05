from dataclasses import dataclass

from app.domain.entities.medication import Medication
from app.domain.repositories.medication_repository import MedicationRepository
from app.domain.repositories.patient_repository import PatientRepository


@dataclass
class CreateMedicationRequest:
    patient_id: str
    name: str
    dosage: str
    schedule_time: str
    visual_description: str | None = None


@dataclass
class CreateMedicationResponse:
    medication: Medication


class CreateMedicationUseCase:

    def __init__(
        self,
        medication_repository: MedicationRepository,
        patient_repository: PatientRepository,
    ) -> None:
        self._medication_repository = medication_repository
        self._patient_repository = patient_repository

    def execute(self, request: CreateMedicationRequest) -> CreateMedicationResponse:
        patient = self._patient_repository.get_by_id(request.patient_id)
        if patient is None:
            raise ValueError("Paciente no encontrado")

        medication = Medication(
            patient_id=request.patient_id,
            name=request.name.strip(),
            dosage=request.dosage,
            schedule_time=request.schedule_time,
            visual_description=request.visual_description,
        )
        saved = self._medication_repository.save(medication)
        return CreateMedicationResponse(medication=saved)
