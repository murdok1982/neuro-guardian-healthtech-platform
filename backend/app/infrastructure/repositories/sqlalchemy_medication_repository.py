from typing import List, Optional

from sqlalchemy.orm import Session

from app.domain.entities.medication import Medication
from app.domain.repositories.medication_repository import MedicationRepository
from app.models import Medication as MedicationModel


class SQLAlchemyMedicationRepository(MedicationRepository):

    def __init__(self, db: Session) -> None:
        self._db = db

    def get_by_id(self, medication_id: str) -> Optional[Medication]:
        db_med = self._db.query(MedicationModel).filter(MedicationModel.id == medication_id).first()
        if db_med is None:
            return None
        return self._to_domain(db_med)

    def get_by_patient_id(self, patient_id: str) -> List[Medication]:
        db_meds = (
            self._db.query(MedicationModel)
            .filter(MedicationModel.patient_id == patient_id, MedicationModel.is_active == True)
            .all()
        )
        return [self._to_domain(m) for m in db_meds]

    def save(self, medication: Medication) -> Medication:
        db_med = MedicationModel(
            id=medication.id,
            patient_id=medication.patient_id,
            name=medication.name,
            dosage=medication.dosage,
            schedule_time=medication.schedule_time,
            visual_description=medication.visual_description,
            is_active=medication.is_active,
        )
        self._db.add(db_med)
        self._db.commit()
        self._db.refresh(db_med)
        return self._to_domain(db_med)

    def update(self, medication: Medication) -> Medication:
        db_med = self._db.query(MedicationModel).filter(MedicationModel.id == medication.id).first()
        if db_med is None:
            raise ValueError(f"Medicación {medication.id} no encontrada")
        db_med.name = medication.name
        db_med.dosage = medication.dosage
        db_med.schedule_time = medication.schedule_time
        db_med.visual_description = medication.visual_description
        db_med.is_active = medication.is_active
        self._db.commit()
        return self._to_domain(db_med)

    def deactivate(self, medication_id: str) -> None:
        db_med = self._db.query(MedicationModel).filter(MedicationModel.id == medication_id).first()
        if db_med is not None:
            db_med.is_active = False
            self._db.commit()

    @staticmethod
    def _to_domain(db_med: MedicationModel) -> Medication:
        return Medication(
            id=db_med.id,
            patient_id=db_med.patient_id,
            name=db_med.name,
            dosage=db_med.dosage,
            schedule_time=db_med.schedule_time,
            visual_description=db_med.visual_description,
            is_active=db_med.is_active,
        )
