import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class CheckInDeskBase(BaseModel):
    code: str
    zone: str = "1"
    throughput_per_hour: int = 40
    is_active: bool = True


class CheckInDeskCreate(CheckInDeskBase):
    pass


class CheckInDeskOut(CheckInDeskBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID


class CheckInAssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    flight_id: uuid.UUID
    desk_id: uuid.UUID
    start_time: datetime
    end_time: datetime


class CheckInOptimizationRequest(BaseModel):
    window_start: datetime
    window_end: datetime
    interval_minutes: int = 30
    queue_penalty: float = 1.0  # H
    desk_cost: float = 0.2  # S
    max_queue_ratio: float = 0.3  # alpha
    open_before_minutes: int = 120
    close_after_minutes: int = 30


class CheckInOptimizationResult(BaseModel):
    objective_value: float
    solver_status: str
    assignments: list[CheckInAssignmentOut]
