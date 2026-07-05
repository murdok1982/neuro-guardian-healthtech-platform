from typing import List, Optional

from sqlalchemy.orm import Session

from app.domain.entities.patient import Patient
from app.domain.repositories.patient_repository import PatientRepository
from app.models import Patient as PatientModel


class SQLAlchemyPatientRepository(PatientRepository):

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, patient_id: str) -> Optional[Patient]:
        db_patient = self._db.query(PatientModel).filter(PatientModel.id == patient_id).first()
        if db_patient is None:
            return None
        return self._to_domain(db_patient)

    def get_by_user_id(self, user_id: str) -> Optional[Patient]:
        db_patient = self._db.query(PatientModel).filter(PatientModel.user_id == user_id).first()
        if db_patient is None:
            return None
        return self._to_domain(db_patient)

    def get_by_caregiver_id(self, caregiver_id: str) -> List[Patient]:
        db_patients = (
            self._db.query(PatientModel)
            .filter(PatientModel.caregiver_id == caregiver_id)
            .all()
        )
        return [self._to_domain(p) for p in db_patients]

    def save(self, patient: Patient) -> Patient:
        db_patient = PatientModel(
            id=patient.id,
            user_id=patient.user_id,
            caregiver_id=patient.caregiver_id,
            address=patient.address,
            home_lat=patient.home_lat,
            home_lng=patient.home_lng,
            safe_radius_meters=patient.safe_radius_meters,
            last_known_lat=patient.last_known_lat,
            last_known_lng=patient.last_known_lng,
            last_known_status=patient.last_known_status,
        )
        self._db.add(db_patient)
        self._db.commit()
        self._db.refresh(db_patient)
        return self._to_domain(db_patient)

    def update(self, patient: Patient) -> Patient:
        db_patient = self._db.query(PatientModel).filter(PatientModel.id == patient.id).first()
        if db_patient is None:
            raise ValueError(f"Paciente {patient.id} no encontrado")
        db_patient.address = patient.address
        db_patient.home_lat = patient.home_lat
        db_patient.home_lng = patient.home_lng
        db_patient.safe_radius_meters = patient.safe_radius_meters
        db_patient.last_known_lat = patient.last_known_lat
        db_patient.last_known_lng = patient.last_known_lng
        db_patient.last_known_status = patient.last_known_status
        self._db.commit()
        return self._to_domain(db_patient)

    def exists_by_user_id(self, user_id: str) -> bool:
        return self._db.query(PatientModel).filter(PatientModel.user_id == user_id).first() is not None

    @staticmethod
    def _to_domain(db_patient: PatientModel) -> Patient:
        return Patient(
            id=db_patient.id,
            user_id=db_patient.user_id,
            caregiver_id=db_patient.caregiver_id,
            address=db_patient.address,
            home_lat=db_patient.home_lat,
            home_lng=db_patient.home_lng,
            safe_radius_meters=db_patient.safe_radius_meters,
            last_known_lat=db_patient.last_known_lat,
            last_known_lng=db_patient.last_known_lng,
            last_known_status=db_patient.last_known_status,
        )
