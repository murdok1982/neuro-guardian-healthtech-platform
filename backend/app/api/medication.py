import logging
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.models import Medication, MedicationLog, Patient, User
from app.schemas.medication import MedicationCreate, MedicationResponse
from app.schemas.medication_log import MedicationLogResponse
from app.api.deps import get_current_active_user, require_caregiver

logger = logging.getLogger(__name__)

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


@router.get("/pending", response_model=List[MedicationResponse])
def get_pending_medications(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[MedicationResponse]:
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Este endpoint es exclusivo para pacientes",
        )
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Perfil de paciente no encontrado",
        )

    meds = db.query(Medication).filter(
        Medication.patient_id == patient.id,
        Medication.is_active == True,
    ).all()
    return meds


class MedicationScheduleItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: str
    name: str
    dosage: str
    schedule_time: str
    is_due: bool
    is_confirmed: bool


@router.get("/schedule/today", response_model=List[MedicationScheduleItem])
def get_today_schedule(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[MedicationScheduleItem]:
    if current_user.is_caregiver:
        raise HTTPException(status_code=403, detail="Solo accesible por pacientes")
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")
    meds = db.query(Medication).filter(
        Medication.patient_id == patient.id,
        Medication.is_active == True,
    ).all()
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    result = []
    for med in meds:
        confirmed_today = db.query(MedicationLog).filter(
            MedicationLog.medication_id == med.id,
            MedicationLog.confirmed_at >= today_start,
        ).first() is not None
        is_due = False
        try:
            h, m = map(int, (med.schedule_time or '').split(':'))
            scheduled = now.replace(hour=h, minute=m, second=0, microsecond=0)
            is_due = now >= scheduled
        except (ValueError, AttributeError):
            pass
        result.append(MedicationScheduleItem(
            id=med.id,
            name=med.name,
            dosage=med.dosage or '',
            schedule_time=med.schedule_time or '',
            is_due=is_due,
            is_confirmed=confirmed_today,
        ))
    return result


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


@router.post("/{medication_id}/confirm", response_model=MedicationLogResponse, status_code=status.HTTP_201_CREATED)
def confirm_medication(
    medication_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> MedicationLogResponse:
    """
    El paciente confirma que tomó una medicación.
    Verifica ownership: medication → patient → user_id == current_user.id
    Solo el propio paciente (no el cuidador) puede confirmar toma.
    """
    med = db.query(Medication).filter(Medication.id == medication_id).first()
    if not med:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Medicación no encontrada")

    # Verificar que la medicación pertenece a un paciente cuyo user_id es el usuario autenticado
    patient = db.query(Patient).filter(Patient.id == med.patient_id).first()
    if not patient:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Paciente no encontrado")

    if patient.user_id is None:
        raise HTTPException(status_code=500, detail="Error de integridad: paciente sin usuario asociado")

    if str(patient.user_id) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para confirmar esta medicación",
        )

    from app.models import MedicationLogStatus
    log_entry = MedicationLog(medication_id=medication_id, status=MedicationLogStatus.confirmed)
    db.add(log_entry)
    db.commit()

    logger.info("Confirmación de medicación registrada: paciente_id=%s", str(patient.id))

    return MedicationLogResponse(ok=True, logged_at=datetime.now(timezone.utc))
