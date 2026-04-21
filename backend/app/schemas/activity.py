from datetime import datetime
from pydantic import BaseModel


class ActivityEventResponse(BaseModel):
    """Representa un evento de actividad reciente del paciente visible para el cuidador."""

    id: str
    event_type: str   # "medication_confirmed" | "geofence_alert" | "sos"
    description: str
    occurred_at: datetime
    severity: str     # "info" | "warning" | "critical"

    class Config:
        from_attributes = True
