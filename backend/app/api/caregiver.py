from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models import User, Patient
from app.schemas.caregiver import CaregiverDashboardResponse
from app.api.deps import require_caregiver

router = APIRouter()


@router.get("/{caregiver_id}/dashboard", response_model=CaregiverDashboardResponse)
def get_dashboard(
    caregiver_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_caregiver)
):
    # SEGURIDAD: solo el propio cuidador puede ver su dashboard
    if str(current_user.id) != caregiver_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="No puedes acceder al dashboard de otro cuidador"
        )

    caregiver = db.query(User).filter(
        User.id == caregiver_id,
        User.is_caregiver == True
    ).first()
    if not caregiver:
        raise HTTPException(status_code=404, detail="Cuidador no encontrado")

    patients = db.query(Patient).filter(Patient.caregiver_id == caregiver_id).all()
    active_alerts = sum(1 for p in patients if p.last_known_status != "OK")

    return {
        "caregiver_id": caregiver_id,
        "active_alerts": active_alerts,
        "patients": patients
    }
