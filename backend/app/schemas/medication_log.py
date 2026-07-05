from datetime import datetime
from pydantic import BaseModel, ConfigDict


class MedicationLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ok: bool = True
    logged_at: datetime
