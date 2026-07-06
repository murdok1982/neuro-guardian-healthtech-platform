import logging
from datetime import datetime, timezone
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.api.deps import (
    get_current_active_user,
    get_current_patient_profile,
    require_caregiver,
    verify_patient_access,
)
from app.core.database import get_db
from app.models import Medication, MedicationLog, MedicationLogStatus, Patient, User
from app.schemas.medication import MedicationCreate, MedicationResponse
from app.schemas.medication_log import MedicationLogResponse

logger = logging.getLogger(__name__)

router = APIRouter()


def _get_patient(patient_id: str, current_user: User, db: Session) -> Patient:
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    verify_patient_access(patient, current_user)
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
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=now.tzinfo)
    confirmed_ids = {
        row[0] for row in db.query(MedicationLog.medication_id).filter(
            MedicationLog.medication_id.in_([m.id for m in meds]),
            MedicationLog.confirmed_at >= today_start,
        ).all()
    }
    result = []
    for med in meds:
        confirmed_today = med.id in confirmed_ids
        is_due = False
        try:
            h, m = map(int, (med.schedule_time or "").split(":"))
            scheduled = now.replace(hour=h, minute=m, second=0, microsecond=0)
            is_due = now >= scheduled
        except (ValueError, AttributeError):
            logger.warning(
                "Formato de schedule_time inválido para una medicación"
            )
        result.append(MedicationScheduleItem(
            id=med.id,
            name=med.name,
            dosage=med.dosage or "",
            schedule_time=med.schedule_time or "",
            is_due=is_due,
            is_confirmed=confirmed_today,
        ))
    return result


@router.post("/", response_model=MedicationResponse)
def create_medication(
    med: MedicationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
):
    _get_patient(str(med.patient_id), current_user, db)

    db_med = Medication(
        patient_id=med.patient_id,
        name=med.name,
        dosage=med.dosage,
        schedule_time=med.schedule_time,
        visual_description=med.visual_description,  # type: ignore[arg-type]
        is_active=True,
    )
    db.add(db_med)
    db.commit()
    db.refresh(db_med)
    return db_med


@router.get("/patient/{patient_id}", response_model=List[MedicationResponse])
def get_patient_medications(
    patient_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    _get_patient(patient_id, current_user, db)
    meds = db.query(Medication).filter(
        Medication.patient_id == patient_id,
        Medication.is_active == True,
    ).all()
    return meds


@router.post(
    "/{medication_id}/confirm",
    response_model=MedicationLogResponse,
    status_code=status.HTTP_201_CREATED,
)
def confirm_medication(
    medication_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> MedicationLogResponse:
    med = db.query(Medication).filter(Medication.id == medication_id).first()
    if not med:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicación no encontrada",
        )

    patient = db.query(Patient).filter(Patient.id == med.patient_id).first()
    if not patient:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Paciente no encontrado",
        )

    if patient.user_id is None:
        raise HTTPException(
            status_code=500, detail="Error de integridad: paciente sin usuario asociado"
        )

    if str(patient.user_id) != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para confirmar esta medicación",
        )

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0, tzinfo=now.tzinfo)
    already_confirmed = db.query(MedicationLog).filter(
        MedicationLog.medication_id == medication_id,
        MedicationLog.confirmed_at >= today_start,
    ).first()
    if already_confirmed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Esta medicación ya fue confirmada hoy",
        )

    log_entry = MedicationLog(
        medication_id=medication_id,
        status=MedicationLogStatus.confirmed,
    )
    db.add(log_entry)
    db.commit()

    logger.info(
        "Confirmación de medicación registrada correctamente"
    )

    return MedicationLogResponse(ok=True, logged_at=datetime.now(timezone.utc))


class MedicationUpdate(BaseModel):
    name: Optional[str] = None
    dosage: Optional[str] = None
    schedule_time: Optional[str] = None
    visual_description: Optional[str] = None


@router.put("/{medication_id}", response_model=MedicationResponse)
def update_medication(
    medication_id: str,
    data: MedicationUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
) -> MedicationResponse:
    med = db.query(Medication).filter(Medication.id == medication_id).first()
    if not med:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicación no encontrada",
        )
    _get_patient(str(med.patient_id), current_user, db)

    if data.name is not None:
        med.name = data.name
    if data.dosage is not None:
        med.dosage = data.dosage
    if data.schedule_time is not None:
        med.schedule_time = data.schedule_time
    if data.visual_description is not None:
        med.visual_description = data.visual_description

    db.commit()
    db.refresh(med)
    return med


@router.delete("/{medication_id}", status_code=status.HTTP_204_NO_CONTENT)
def deactivate_medication(
    medication_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
) -> None:
    med = db.query(Medication).filter(Medication.id == medication_id).first()
    if not med:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Medicación no encontrada",
        )
    _get_patient(str(med.patient_id), current_user, db)

    med.is_active = False
    db.commit()
