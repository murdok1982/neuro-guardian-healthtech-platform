from dataclasses import dataclass

from app.domain.entities.patient import Patient
from app.domain.repositories.patient_repository import PatientRepository


@dataclass
class AcceptInvitationRequest:
    invitation_id: str
    user_id: str
    caregiver_id: str


@dataclass
class AcceptInvitationResponse:
    patient: Patient


class AcceptInvitationUseCase:

    def __init__(self, patient_repository: PatientRepository) -> None:
        self._patient_repository = patient_repository

    def execute(self, request: AcceptInvitationRequest) -> AcceptInvitationResponse:
        existing = self._patient_repository.get_by_user_id(request.user_id)
        if existing is not None:
            if str(existing.caregiver_id) != str(request.caregiver_id):
                raise ValueError("Ya estás vinculado a otro cuidador")
            return AcceptInvitationResponse(patient=existing)

        patient = Patient(
            user_id=request.user_id,
            caregiver_id=request.caregiver_id,
        )
        saved = self._patient_repository.save(patient)
        return AcceptInvitationResponse(patient=saved)
