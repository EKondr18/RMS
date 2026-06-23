import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class StaffBase(BaseModel):
    full_name: str
    role: str = "RAMP_AGENT"
    qualifications: str = ""


class StaffCreate(StaffBase):
    pass


class StaffOut(StaffBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID


class ShiftAssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    staff_id: uuid.UUID
    start_time: datetime
    end_time: datetime
    task: str
