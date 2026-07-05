from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user
from app.core.container import get_container
from app.core.database import get_db
from app.core.event_store import EventStore
from app.models import User as UserModel

router = APIRouter()


@router.get("/me/events", summary="Eventos del paciente (v2)",
            description="Obtiene todos los eventos de dominio asociados al paciente")
def get_patient_events(
    db: Session = Depends(get_db),
    current_user: UserModel = Depends(get_current_active_user),
):
    if current_user.is_caregiver:
        from fastapi import HTTPException
        raise HTTPException(status_code=403, detail="Solo para pacientes")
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
