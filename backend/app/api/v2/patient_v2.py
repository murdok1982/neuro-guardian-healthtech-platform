from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_current_active_user, require_patient, verify_patient_access
from app.core.database import get_db
from app.core.event_store import EventStore
from app.core.limiter import limiter
from app.core.push_notifications import notify_sos
from app.models import (
    CaregiverInvitation, InvitationStatus, Patient, User as UserModel,
)
from app.schemas.invitation import InvitationResponse
from app.schemas.patient import PatientResponse, PatientSummaryResponse, PatientUpdateLocation

router = APIRouter()


@router.get("/me/profile", response_model=PatientResponse,
            summary="Perfil del paciente (v2)",
            description="Obtiene el perfil del paciente autenticado")
def get_my_patient_profile_v2(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_patient),
):
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")
    return patient


@router.get("/me/summary", response_model=PatientSummaryResponse,
            summary="Resumen del paciente (v2)",
            description="Obtiene un resumen con métricas clave del paciente")
def get_my_patient_summary_v2(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_patient),
):
    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")
    from app.models import Medication
    medications = (
        db.query(Medication)
        .filter(Medication.patient_id == patient.id, Medication.is_active == True)
        .order_by(Medication.schedule_time.asc())
        .all()
    )
    next_med = next((med for med in medications if med.schedule_time), None)
    return PatientSummaryResponse(
        patient_id=patient.id,
        caregiver_id=patient.caregiver_id,
        last_known_status=patient.last_known_status or "OK",
        active_medications_count=len(medications),
        next_medication_name=next_med.name if next_med else None,
        next_medication_time=next_med.schedule_time if next_med else None,
    )


@router.get("/me/events", summary="Eventos del paciente (v2)",
            description="Obtiene todos los eventos de dominio asociados al paciente")
def get_patient_events(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_patient),
):
    event_store = EventStore(db)
    events = event_store.get_events("Patient", str(current_user.id))
    return [
        {
            "id": e.id,
            "event_type": e.event_type,
            "data": e.data,
            "version": e.version,
            "created_at": e.created_at.isoformat(),
        }
        for e in events
    ]


@router.post("/{patient_id}/location", response_model=PatientResponse,
             summary="Actualizar ubicación (v2)",
             description="Actualiza la ubicación del paciente")
def update_location_v2(
    patient_id: str,
    location_data: PatientUpdateLocation,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    verify_patient_access(patient, current_user)
    patient.last_known_lat = location_data.lat
    patient.last_known_lng = location_data.lng
    patient.last_known_status = location_data.status
    db.commit()
    db.refresh(patient)
    return patient


@router.post("/{patient_id}/sos", summary="Activar SOS (v2)")
@limiter.limit("3/minute")
def trigger_sos_v2(
    patient_id: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")
    verify_patient_access(patient, current_user)
    if patient.last_known_status == "SOS":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya hay una alerta SOS activa para este paciente",
        )
    patient.last_known_status = "SOS"
    db.commit()
    caregiver = db.query(UserModel).filter(UserModel.id == patient.caregiver_id).first()
    if caregiver and caregiver.device_token:
        import asyncio
        asyncio.create_task(notify_sos(caregiver.device_token, patient_id))
    return {"message": "SOS activado. Se ha notificado al cuidador."}


@router.get("/invitations/pending", response_model=List[InvitationResponse],
            summary="Invitaciones pendientes (v2)")
def get_pending_invitations_v2(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_patient),
):
    invitations = (
        db.query(CaregiverInvitation)
        .options(selectinload(CaregiverInvitation.caregiver))
        .filter(
            CaregiverInvitation.patient_email == current_user.email,
            CaregiverInvitation.status == InvitationStatus.pending,
            CaregiverInvitation.expires_at > datetime.now(timezone.utc),
        )
        .all()
    )
    return [
        InvitationResponse(
            id=inv.id,
            caregiver_id=inv.caregiver_id,
            status=inv.status,
            created_at=inv.created_at,
            expires_at=inv.expires_at,
            caregiver_full_name=inv.caregiver.full_name if inv.caregiver else None,
        )
        for inv in invitations
    ]
