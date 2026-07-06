from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.orm import Session, selectinload

from app.api.deps import require_caregiver, verify_patient_access
from app.core.database import get_db
from app.models import Medication, MedicationLog, Patient, User as UserModel
from app.schemas.activity import ActivityEventResponse
from app.schemas.patient import PatientResponse

router = APIRouter()


class CaregiverDashboardV2(BaseModel):
    caregiver_id: str
    patient_count: int
    active_alerts: int
    patients: List[PatientResponse]
    recent_activity: List[ActivityEventResponse]


@router.get("/dashboard", response_model=CaregiverDashboardV2,
            summary="Dashboard completo (v2)",
            description="Dashboard del cuidador con pacientes, alertas y actividad reciente")
def get_dashboard_v2(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_caregiver),
):
    patients = db.query(Patient).options(
        selectinload(Patient.user),
    ).filter(Patient.caregiver_id == current_user.id).all()

    patient_ids = [p.id for p in patients]
    active_alerts = sum(1 for p in patients if p.last_known_status != "OK")

    med_logs = []
    if patient_ids:
        med_logs = (
            db.query(MedicationLog)
            .join(Medication, MedicationLog.medication_id == Medication.id)
            .filter(Medication.patient_id.in_(patient_ids))
            .order_by(MedicationLog.confirmed_at.desc())
            .limit(10)
            .all()
        )

    events: List[ActivityEventResponse] = []
    for log in med_logs:
        events.append(ActivityEventResponse(
            id=log.id,
            event_type="medication_confirmed",
            description="Medicación confirmada",
            occurred_at=log.confirmed_at,
            severity="info",
        ))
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

    return CaregiverDashboardV2(
        caregiver_id=str(current_user.id),
        patient_count=len(patients),
        active_alerts=active_alerts,
        patients=[PatientResponse.model_validate(p) for p in patients],
        recent_activity=events[:10],
    )


@router.get("/dashboard/summary", summary="Dashboard resumido (v2)",
            description="Versión mejorada del dashboard con datos de las vistas materializadas")
def get_dashboard_summary_v2(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_caregiver),
):
    result = db.execute(
        text("SELECT * FROM caregiver_dashboard_summary WHERE caregiver_id = :cid"),
        {"cid": str(current_user.id)},
    ).fetchone()
    if result is None:
        return {"patient_count": 0, "active_alerts": 0}
    return {
        "patient_count": result.patient_count,
        "active_alerts": result.active_alerts,
        "last_activity": result.last_activity.isoformat() if hasattr(result, "last_activity") and result.last_activity else None,
    }


@router.get("/activity", response_model=List[ActivityEventResponse],
            summary="Actividad del cuidador (v2)")
def get_caregiver_activity_v2(
    limit: int = Query(default=20, ge=1, le=50),
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_caregiver),
):
    patients = db.query(Patient).options(
        selectinload(Patient.user),
    ).filter(Patient.caregiver_id == current_user.id).all()
    patient_ids = [p.id for p in patients]

    if not patient_ids:
        return []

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
        events.append(ActivityEventResponse(
            id=log.id,
            event_type="medication_confirmed",
            description="Medicación confirmada",
            occurred_at=log.confirmed_at,
            severity="info",
        ))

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
