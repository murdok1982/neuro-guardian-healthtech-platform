import asyncio
from datetime import datetime, UTC
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, verify_patient_access
from app.core.database import get_db
from app.core.limiter import limiter
from app.core.push_notifications import notify_sos
from app.models import CaregiverInvitation, InvitationStatus, Medication, Patient, User
from app.schemas.invitation import InvitationResponse
from app.schemas.patient import PatientResponse, PatientSummaryResponse, PatientUpdateLocation

router = APIRouter()


def _is_expired(expires_at: datetime) -> bool:
    now = datetime.now(UTC)
    if expires_at.tzinfo is None:
        expires_at = expires_at.astimezone(UTC)
    return expires_at < now


@router.get("/me/profile", response_model=PatientResponse)
def get_my_patient_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.is_caregiver:
        raise HTTPException(status_code=403, detail="Este endpoint es exclusivo para pacientes")

    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")
    return patient


@router.get("/me/summary", response_model=PatientSummaryResponse)
def get_my_patient_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.is_caregiver:
        raise HTTPException(status_code=403, detail="Este endpoint es exclusivo para pacientes")

    patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Perfil de paciente no encontrado")

    medications = (
        db.query(Medication)
        .filter(Medication.patient_id == patient.id, Medication.is_active == True)
        .order_by(Medication.schedule_time.asc())
        .all()
    )

    next_medication = next((med for med in medications if med.schedule_time), None)
    return PatientSummaryResponse(
        patient_id=patient.id,
        caregiver_id=patient.caregiver_id,
        last_known_status=patient.last_known_status or "OK",
        active_medications_count=len(medications),
        next_medication_name=next_medication.name if next_medication else None,
        next_medication_time=next_medication.schedule_time if next_medication else None,
    )


@router.post("/{patient_id}/location", response_model=PatientResponse)
def update_location(
    patient_id: str,
    location_data: PatientUpdateLocation,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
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


@router.post("/{patient_id}/sos")
@limiter.limit("3/minute")
def trigger_sos(
    patient_id: str,
    request: Request,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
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

    caregiver = db.query(User).filter(User.id == patient.caregiver_id).first()
    if caregiver and caregiver.device_token:
        asyncio.create_task(notify_sos(caregiver.device_token, patient_id))

    return {"message": "SOS activado. Se ha notificado al cuidador."}


@router.get("/invitations/pending", response_model=List[InvitationResponse])
def get_pending_invitations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[InvitationResponse]:
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción no está disponible para cuidadores",
        )

    invitations = (
        db.query(CaregiverInvitation)
        .filter(
            CaregiverInvitation.patient_email == current_user.email,
            CaregiverInvitation.status == InvitationStatus.pending,
            CaregiverInvitation.expires_at > datetime.now(UTC),
        )
        .all()
    )

    result: List[InvitationResponse] = []
    for inv in invitations:
        caregiver = db.query(User).filter(User.id == inv.caregiver_id).first()
        result.append(
            InvitationResponse(
                id=inv.id,
                caregiver_id=inv.caregiver_id,
                status=inv.status,
                created_at=inv.created_at,
                expires_at=inv.expires_at,
                caregiver_full_name=caregiver.full_name if caregiver else None,
            )
        )

    return result


@router.post("/invitations/{invitation_id}/accept")
def accept_invitation(
    invitation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción no está disponible para cuidadores",
        )

    invitation = (
        db.query(CaregiverInvitation)
        .filter(
            CaregiverInvitation.id == invitation_id,
            CaregiverInvitation.patient_email == current_user.email,
            CaregiverInvitation.status == InvitationStatus.pending,
        )
        .first()
    )

    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invitación no encontrada",
        )

    if _is_expired(invitation.expires_at):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La invitación ha expirado",
        )

    existing_patient = (
        db.query(Patient).filter(Patient.user_id == current_user.id).first()
    )
    if existing_patient:
        if str(existing_patient.caregiver_id) != str(invitation.caregiver_id):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Ya estás vinculado a otro cuidador",
            )
    else:
        patient = Patient(
            user_id=current_user.id,
            caregiver_id=invitation.caregiver_id,
        )
        db.add(patient)

    invitation.status = InvitationStatus.accepted
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Ya estás vinculado a un cuidador",
        )

    return {"ok": True}


@router.post("/invitations/{invitation_id}/reject")
def reject_invitation(
    invitation_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción no está disponible para cuidadores",
        )

    invitation = (
        db.query(CaregiverInvitation)
        .filter(
            CaregiverInvitation.id == invitation_id,
            CaregiverInvitation.patient_email == current_user.email,
            CaregiverInvitation.status == InvitationStatus.pending,
        )
        .first()
    )

    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invitación no encontrada",
        )

    if _is_expired(invitation.expires_at):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La invitación ha expirado",
        )

    invitation.status = InvitationStatus.rejected
    db.commit()

    return {"ok": True}
