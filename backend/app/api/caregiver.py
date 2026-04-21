from datetime import datetime, timedelta, timezone, UTC
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field as PydanticField
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.limiter import limiter
from app.models import User, Patient, Medication, MedicationLog, CaregiverInvitation, InvitationStatus
from app.schemas.caregiver import CaregiverDashboardResponse
from app.schemas.activity import ActivityEventResponse
from app.schemas.invitation import InvitationCreate, InvitationResponse
from app.api.deps import require_caregiver

router = APIRouter()


@router.get("/{caregiver_id}/dashboard", response_model=CaregiverDashboardResponse)
def get_dashboard(
    caregiver_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
):
    # SEGURIDAD: solo el propio cuidador puede ver su dashboard
    if str(current_user.id) != caregiver_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No puedes acceder al dashboard de otro cuidador",
        )

    caregiver = db.query(User).filter(
        User.id == caregiver_id,
        User.is_caregiver == True,
    ).first()
    if not caregiver:
        raise HTTPException(status_code=404, detail="Cuidador no encontrado")

    patients = db.query(Patient).filter(Patient.caregiver_id == caregiver_id).all()
    active_alerts = sum(1 for p in patients if p.last_known_status != "OK")

    return {
        "caregiver_id": caregiver_id,
        "active_alerts": active_alerts,
        "patients": patients,
    }


@router.get("/activity", response_model=List[ActivityEventResponse])
def get_caregiver_activity(
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
) -> List[ActivityEventResponse]:
    """
    Devuelve el feed de actividad reciente de los pacientes del cuidador autenticado.
    Actualmente incluye logs de confirmación de medicación.
    """
    patients = db.query(Patient).filter(Patient.caregiver_id == current_user.id).all()
    patient_ids = [p.id for p in patients]

    if not patient_ids:
        return []

    # Logs de medicación de los pacientes supervisados, ordenados por más reciente
    med_logs = (
        db.query(MedicationLog)
        .join(Medication, MedicationLog.medication_id == Medication.id)
        .filter(Medication.patient_id.in_(patient_ids))
        .order_by(MedicationLog.confirmed_at.desc())
        .limit(limit)
        .all()
    )

    events: List[ActivityEventResponse] = []
    for log in med_logs:
        events.append(
            ActivityEventResponse(
                id=log.id,
                event_type="medication_confirmed",
                description="Medicación confirmada",
                occurred_at=log.confirmed_at,
                severity="info",
            )
        )

    # Eventos SOS: pacientes con estado SOS activo
    sos_patients = [p for p in patients if p.last_known_status == "SOS"]
    for p in sos_patients:
        events.append(ActivityEventResponse(
            id=f"sos-{p.id}",
            event_type="sos",
            description="Alerta SOS activa",
            occurred_at=datetime.now(timezone.utc),
            severity="critical",
        ))

    events.sort(key=lambda e: e.occurred_at, reverse=True)
    return events[:limit]


@router.post("/invitations", response_model=InvitationResponse, status_code=201)
@limiter.limit("10/hour")
def create_invitation(
    request: Request,
    data: InvitationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
) -> InvitationResponse:
    """
    El cuidador invita a un paciente por email. El paciente debe aceptar
    antes de que se pueda completar la vinculación.
    """
    # Anti-spam: máximo 10 invitaciones pendientes por cuidador
    pending_count = (
        db.query(CaregiverInvitation)
        .filter(
            CaregiverInvitation.caregiver_id == current_user.id,
            CaregiverInvitation.status == InvitationStatus.pending,
        )
        .count()
    )
    if pending_count >= 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tienes demasiadas invitaciones pendientes. Espera a que sean respondidas.",
        )

    # Verificar que el usuario destino existe (sin revelar si existe o no — mismo mensaje genérico)
    target_user = db.query(User).filter(
        User.email == data.patient_email,
        User.is_caregiver == False,
        User.is_active == True,
    ).first()
    if not target_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No se pudo procesar la invitación",
        )

    # Sin invitaciones pendientes duplicadas para el mismo email desde este cuidador
    duplicate = db.query(CaregiverInvitation).filter(
        CaregiverInvitation.caregiver_id == current_user.id,
        CaregiverInvitation.patient_email == data.patient_email,
        CaregiverInvitation.status == InvitationStatus.pending,
    ).first()
    if duplicate:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="No se pudo procesar la invitación",
        )

    now = datetime.now(UTC)
    invitation = CaregiverInvitation(
        caregiver_id=current_user.id,
        patient_email=data.patient_email,
        status=InvitationStatus.pending,
        expires_at=now + timedelta(days=7),
    )
    db.add(invitation)
    db.commit()
    db.refresh(invitation)

    return InvitationResponse(
        id=invitation.id,
        caregiver_id=invitation.caregiver_id,
        status=invitation.status,
        created_at=invitation.created_at,
        expires_at=invitation.expires_at,
        caregiver_full_name=current_user.full_name,
    )


class PatientCreate(BaseModel):
    user_id: str
    address: Optional[str] = None
    home_lat: Optional[float] = None
    home_lng: Optional[float] = None
    safe_radius_meters: int = 500


class GeofenceUpdate(BaseModel):
    home_lat: float = PydanticField(ge=-90, le=90)
    home_lng: float = PydanticField(ge=-180, le=180)
    safe_radius_meters: int = PydanticField(ge=50, le=10000, default=500)


@router.post("/patients", status_code=201)
@limiter.limit("5/minute")
def create_patient_profile(
    request: Request,
    data: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
):
    target = db.query(User).filter(User.id == data.user_id, User.is_caregiver == False).first()
    if not target:
        raise HTTPException(status_code=400, detail="No se pudo completar la vinculación")

    # SEGURIDAD: requiere invitación aceptada por el paciente antes de vincular
    accepted_invitation = db.query(CaregiverInvitation).filter(
        CaregiverInvitation.caregiver_id == current_user.id,
        CaregiverInvitation.patient_email == target.email,
        CaregiverInvitation.status == InvitationStatus.accepted,
    ).first()
    if not accepted_invitation:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Se requiere invitación aceptada por el paciente",
        )

    existing = db.query(Patient).filter(Patient.user_id == data.user_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="No se pudo completar la vinculación")

    patient = Patient(
        user_id=data.user_id,
        caregiver_id=current_user.id,
        address=data.address,
        home_lat=data.home_lat,
        home_lng=data.home_lng,
        safe_radius_meters=data.safe_radius_meters,
    )
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return {"id": patient.id, "user_id": patient.user_id, "caregiver_id": patient.caregiver_id}


@router.put("/patients/{patient_id}/geofence")
def update_geofence(
    patient_id: str,
    data: GeofenceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver),
):
    patient = db.query(Patient).filter(
        Patient.id == patient_id,
        Patient.caregiver_id == current_user.id,
    ).first()
    if not patient:
        raise HTTPException(status_code=404, detail="Paciente no encontrado o no autorizado")
    patient.home_lat = data.home_lat
    patient.home_lng = data.home_lng
    patient.safe_radius_meters = data.safe_radius_meters
    db.commit()
    return {"ok": True, "safe_radius_meters": data.safe_radius_meters}
