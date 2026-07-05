from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import require_caregiver
from app.core.container import get_container
from app.core.database import get_db
from app.models import User as UserModel

router = APIRouter()


@router.get("/dashboard/summary", summary="Dashboard resumido (v2)",
            description="Versión mejorada del dashboard con datos de las vistas materializadas")
def get_dashboard_summary_v2(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(require_caregiver),
):
    from sqlalchemy import text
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
