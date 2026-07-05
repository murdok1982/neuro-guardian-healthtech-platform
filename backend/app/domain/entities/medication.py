import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Medication:
    patient_id: str
    name: str
    dosage: str
    schedule_time: str
    visual_description: Optional[str] = None
    is_active: bool = True
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
