import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class User:
    email: str
    full_name: str
    hashed_password: str
    is_caregiver: bool = False
    is_active: bool = True
    device_token: Optional[str] = None
    phone_number: Optional[str] = None
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
