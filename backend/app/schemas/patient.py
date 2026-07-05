from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator
from typing import Optional, Self


class PatientBase(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    caregiver_id: str
    address: Optional[str] = None
    safe_radius_meters: int = 500


class PatientCreate(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    user_id: str
    address: Optional[str] = None
    home_lat: Optional[float] = None
    home_lng: Optional[float] = None
    safe_radius_meters: int = Field(default=500, ge=50, le=10000)

class PatientUpdateLocation(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    lat: float
    lng: float
    status: str = "OK"

    @field_validator("lat")
    @classmethod
    def validate_lat(cls, v: float) -> float:
        if not (-90 <= v <= 90):
            raise ValueError("lat debe estar entre -90 y 90")
        return v

    @field_validator("lng")
    @classmethod
    def validate_lng(cls, v: float) -> float:
        if not (-180 <= v <= 180):
            raise ValueError("lng debe estar entre -180 y 180")
        return v

    @field_validator("status")
    @classmethod
    def validate_status(cls, v: str) -> str:
        valid = {"OK", "CONFUSED", "SOS", "WANDERING"}
        if v not in valid:
            raise ValueError(f"status debe ser uno de {valid}")
        return v

    @model_validator(mode="after")
    def check_coordinates(self) -> Self:
        if self.lat == 0.0 and self.lng == 0.0:
            raise ValueError("Coordenadas (0,0) no válidas para ubicación real")
        return self

class PatientResponse(PatientBase):
    id: str
    home_lat: Optional[float] = None
    home_lng: Optional[float] = None
    last_known_lat: Optional[float] = None
    last_known_lng: Optional[float] = None
    last_known_status: str


class PatientSummaryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    patient_id: str
    caregiver_id: str
    last_known_status: str
    active_medications_count: int
    next_medication_name: Optional[str] = None
    next_medication_time: Optional[str] = None
