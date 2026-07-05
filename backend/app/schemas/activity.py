from datetime import datetime
from pydantic import BaseModel, ConfigDict


class ActivityEventResponse(BaseModel):
    id: str
    event_type: str
    description: str
    occurred_at: datetime
    severity: str

    model_config = ConfigDict(from_attributes=True)
