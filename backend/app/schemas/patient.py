from pydantic import BaseModel
from typing import Optional

class PatientBase(BaseModel):
    user_id: str
    caregiver_id: str
    address: Optional[str] = None
    safe_radius_meters: int = 500

class PatientCreate(PatientBase):
    pass

class PatientUpdateLocation(BaseModel):
    lat: float
    lng: float
    status: str = "OK"

class PatientResponse(PatientBase):
    id: str
    home_lat: Optional[float] = None
    home_lng: Optional[float] = None
    last_known_lat: Optional[float] = None
    last_known_lng: Optional[float] = None
    last_known_status: str

    class Config:
        from_attributes = True
