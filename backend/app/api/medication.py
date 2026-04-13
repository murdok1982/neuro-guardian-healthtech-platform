from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models import Medication, Patient
from app.schemas.medication import MedicationCreate, MedicationResponse, MedicationConfirm
from app.api.deps import get_current_active_user, require_caregiver
from app.models import User

router = APIRouter()


def _assert_patient_belongs_to_caregiver(patient_id: str, current_user: User, db: Session) -> Patient:
    """Verifica que el paciente pertenece al cuidador autenticado, o que el paciente se consulta a sí mismo."""
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    # El propio paciente puede ver sus datos, o su cuidador asignado
    is_own_patient = str(patient.user_id) == str(current_user.id)
    is_assigned_caregiver = str(patient.caregiver_id) == str(current_user.id)

    if not (is_own_patient or is_assigned_caregiver):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para acceder a los datos de este paciente"
        )
    return patient


@router.post("/", response_model=MedicationResponse)
def create_medication(
    med: MedicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver)   # solo cuidadores crean medicaciones
):
    # Verificar que el paciente pertenece a este cuidador
    _assert_patient_belongs_to_caregiver(str(med.patient_id), current_user, db)

    db_med = Medication(**med.model_dump())
    db.add(db_med)
    db.commit()
    db.refresh(db_med)
    return db_med


@router.get("/patient/{patient_id}", response_model=List[MedicationResponse])
def get_patient_medications(
    patient_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)   # CORREGIDO: antes sin auth
):
    _assert_patient_belongs_to_caregiver(patient_id, current_user, db)
    meds = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True
    ).all()
    return meds


@router.post("/confirm")
def confirm_medication(
    confirm: MedicationConfirm,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)   # CORREGIDO: antes sin auth
):
    med = db.query(Medication).filter(Medication.id == confirm.medication_id).first()
    if not med:
        raise HTTPException(status_code=404, detail="Medicación no encontrada")

    # Verificar que el paciente al que pertenece la medicación está autorizado
    _assert_patient_belongs_to_caregiver(str(med.patient_id), current_user, db)

    # En un MVP real se pasaría confirm.photo_base64 al servicio de visión Edge AI
    return {"message": "Medicación confirmada correctamente."}
