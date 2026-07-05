import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Patient:
    user_id: str
    caregiver_id: str
    address: Optional[str] = None
    home_lat: Optional[float] = None
    home_lng: Optional[float] = None
    safe_radius_meters: int = 500
    last_known_lat: Optional[float] = None
    last_known_lng: Optional[float] = None
    last_known_status: str = "OK"
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
