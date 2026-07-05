from dataclasses import dataclass

from app.domain.entities.patient import Patient
from app.domain.repositories.patient_repository import PatientRepository
from app.domain.value_objects.coordinates import Coordinates


@dataclass
class UpdateGeofenceRequest:
    patient_id: str
    home_lat: float
    home_lng: float
    safe_radius_meters: int


@dataclass
class UpdateGeofenceResponse:
    patient: Patient


class UpdateGeofenceUseCase:

    def __init__(self, patient_repository: PatientRepository) -> None:
        self._patient_repository = patient_repository

    def execute(self, request: UpdateGeofenceRequest) -> UpdateGeofenceResponse:
        Coordinates(request.home_lat, request.home_lng)

        patient = self._patient_repository.get_by_id(request.patient_id)
        if patient is None:
            raise ValueError("Paciente no encontrado")

        patient.home_lat = request.home_lat
        patient.home_lng = request.home_lng
        patient.safe_radius_meters = request.safe_radius_meters

        updated = self._patient_repository.update(patient)
        return UpdateGeofenceResponse(patient=updated)
