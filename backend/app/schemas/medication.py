import re
from pydantic import BaseModel, ConfigDict, field_validator, model_validator
from typing import Optional, Self

class MedicationBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    name: str
    dosage: str
    schedule_time: str
    medication_appearance: Optional[str] = None

    @field_validator("name")
    @classmethod
    def name_not_empty(cls, v: str) -> str:
        v = v.strip()
        if not v:
            raise ValueError("El nombre no puede estar vacío")
        return v

    @model_validator(mode="after")
    def validate_schedule_time(self) -> Self:
        if self.schedule_time and not re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", self.schedule_time):
            raise ValueError("schedule_time debe tener formato HH:MM (24h)")
        return self

class MedicationResponse(MedicationBase):
    id: str
    is_active: bool

class MedicationCreate(MedicationBase):
    patient_id: str
