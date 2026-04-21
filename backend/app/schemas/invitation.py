from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, EmailStr


class InvitationCreate(BaseModel):
    patient_email: EmailStr


class InvitationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    caregiver_id: str
    status: str
    created_at: datetime
    expires_at: datetime
    caregiver_full_name: Optional[str] = None
