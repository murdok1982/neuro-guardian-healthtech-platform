from datetime import datetime
from pydantic import BaseModel


class MedicationLogResponse(BaseModel):
    ok: bool
    logged_at: datetime

    class Config:
        from_attributes = True
