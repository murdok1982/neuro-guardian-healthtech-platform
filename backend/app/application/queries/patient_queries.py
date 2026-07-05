from dataclasses import dataclass
from typing import List, Optional

from app.application.queries.base import Query, QueryHandler
from app.domain.entities.patient import Patient
from app.domain.repositories.patient_repository import PatientRepository


@dataclass
class GetPatientByIdQuery(Query):
    patient_id: str


@dataclass
class GetPatientByIdResult:
    patient: Optional[Patient]


class GetPatientByIdHandler(QueryHandler[GetPatientByIdQuery, GetPatientByIdResult]):

    def __init__(self, patient_repository: PatientRepository) -> None:
        self._patient_repository = patient_repository

    def handle(self, query: GetPatientByIdQuery) -> GetPatientByIdResult:
        patient = self._patient_repository.get_by_id(query.patient_id)
        return GetPatientByIdResult(patient=patient)


@dataclass
class GetPatientsByCaregiverQuery(Query):
    caregiver_id: str


@dataclass
class GetPatientsByCaregiverResult:
    patients: List[Patient]


class GetPatientsByCaregiverHandler(QueryHandler[GetPatientsByCaregiverQuery, GetPatientsByCaregiverResult]):

    def __init__(self, patient_repository: PatientRepository) -> None:
        self._patient_repository = patient_repository

    def handle(self, query: GetPatientsByCaregiverQuery) -> GetPatientsByCaregiverResult:
        patients = self._patient_repository.get_by_caregiver_id(query.caregiver_id)
        return GetPatientsByCaregiverResult(patients=patients)
