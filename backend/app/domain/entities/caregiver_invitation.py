import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Optional


@dataclass
class CaregiverInvitation:
    caregiver_id: str
    patient_email: str
    status: str = "pending"
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    expires_at: Optional[datetime] = None
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
