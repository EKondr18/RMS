import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.milestone import MilestoneCode


class MilestoneSet(BaseModel):
    code: MilestoneCode
    timestamp: datetime
    source: str = "MANUAL"


class MilestoneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    flight_id: uuid.UUID
    code: MilestoneCode
    timestamp: datetime
    source: str
