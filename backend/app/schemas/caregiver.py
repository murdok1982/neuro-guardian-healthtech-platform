from pydantic import BaseModel
from typing import List
from app.schemas.patient import PatientResponse

class CaregiverDashboardResponse(BaseModel):
    caregiver_id: str
    active_alerts: int
    patients: List[PatientResponse]
