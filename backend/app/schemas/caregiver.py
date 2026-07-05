from pydantic import BaseModel, ConfigDict
from typing import List
from app.schemas.patient import PatientResponse

class CaregiverDashboardResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    caregiver_id: str
    active_alerts: int
    patients: List[PatientResponse]
