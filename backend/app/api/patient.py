from datetime import datetime, UTC
from typing import List

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.database import get_db
from app.core.push_notifications import notify_sos
from app.models import Patient, User, CaregiverInvitation, InvitationStatus
from app.schemas.patient import PatientUpdateLocation, PatientResponse
from app.schemas.invitation import InvitationResponse

router = APIRouter()


def _assert_can_update_patient(patient: Patient, current_user: User) -> None:
    """El propio paciente puede actualizar su ubicación; su cuidador asignado también."""
    is_own = str(patient.user_id) == str(current_user.id)
    is_caregiver = str(patient.caregiver_id) == str(current_user.id)
    if not (is_own or is_caregiver):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No tienes permiso para modificar este paciente"
        )


@router.post("/{patient_id}/location", response_model=PatientResponse)
def update_location(
    patient_id: str,
    location_data: PatientUpdateLocation,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    _assert_can_update_patient(patient, current_user)

    patient.last_known_lat = location_data.lat
    patient.last_known_lng = location_data.lng
    patient.last_known_status = location_data.status

    db.commit()
    db.refresh(patient)
    return patient


@router.post("/{patient_id}/sos")
def trigger_sos(
    patient_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    patient = db.query(Patient).filter(Patient.id == patient_id).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado")

    _assert_can_update_patient(patient, current_user)

    patient.last_known_status = "SOS"
    db.commit()

    caregiver = db.query(User).filter(User.id == patient.caregiver_id).first()
    if caregiver and caregiver.device_token:
        background_tasks.add_task(notify_sos, caregiver.device_token, patient_id)

    return {"message": "SOS activado. Se ha notificado al cuidador."}


@router.get("/invitations/pending", response_model=List[InvitationResponse])
def get_pending_invitations(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> List[InvitationResponse]:
    """
    El paciente ve las invitaciones pendientes que ha recibido.
    Solo accesible por usuarios no-cuidadores.
    """
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción no está disponible para cuidadores",
        )

    now = datetime.now(UTC)
    invitations = (
        db.query(CaregiverInvitation)
        .filter(
            CaregiverInvitation.patient_email == current_user.email,
            CaregiverInvitation.status == InvitationStatus.pending,
            CaregiverInvitation.expires_at > now,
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
    """
    El paciente acepta una invitación. Crea el registro Patient si no existe.
    Solo accesible por usuarios no-cuidadores.
    """
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción no está disponible para cuidadores",
        )

    now = datetime.now(UTC)
    invitation = db.query(CaregiverInvitation).filter(
        CaregiverInvitation.id == invitation_id,
        CaregiverInvitation.patient_email == current_user.email,
        CaregiverInvitation.status == InvitationStatus.pending,
    ).first()

    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invitación no encontrada",
        )

    expires_at = invitation.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at < now:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La invitación ha expirado",
        )

    # Verificar si el paciente ya está vinculado a otro cuidador
    existing_patient = db.query(Patient).filter(Patient.user_id == current_user.id).first()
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
    """
    El paciente rechaza una invitación.
    Solo accesible por usuarios no-cuidadores.
    """
    if current_user.is_caregiver:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Esta acción no está disponible para cuidadores",
        )

    invitation = db.query(CaregiverInvitation).filter(
        CaregiverInvitation.id == invitation_id,
        CaregiverInvitation.patient_email == current_user.email,
        CaregiverInvitation.status == InvitationStatus.pending,
    ).first()

    if not invitation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Invitación no encontrada",
        )

    expires_at = invitation.expires_at
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=UTC)
    if expires_at < datetime.now(UTC):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La invitación ha expirado",
        )

    invitation.status = InvitationStatus.rejected
    db.commit()

    return {"ok": True}
