from pydantic import BaseModel
from typing import Optional

class MedicationBase(BaseModel):
    name: str
    dosage: str
    schedule_time: str
    visual_description: Optional[str] = None

class MedicationCreate(MedicationBase):
    patient_id: str

class MedicationResponse(MedicationBase):
    id: str
    is_active: bool

    class Config:
        from_attributes = True

class MedicationConfirm(BaseModel):
    medication_id: str
    # In real world we would send an image for pill recognition
    photo_base64: Optional[str] = None 
