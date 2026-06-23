import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.stand import StandType


class StandBase(BaseModel):
    code: str
    stand_type: StandType = StandType.REMOTE
    max_wingspan_m: float = 36.0
    compatible_aircraft_types: str = ""
    distance_weight: float = 1.0
    supports_international: bool = True
    is_active: bool = True


class StandCreate(StandBase):
    pass


class StandOut(StandBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID


class StandAssignmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    flight_id: uuid.UUID
    stand_id: uuid.UUID
    start_time: datetime
    end_time: datetime
    is_optimized: bool
    is_manual_lock: bool


class StandAssignmentManual(BaseModel):
    flight_id: uuid.UUID
    stand_id: uuid.UUID
    start_time: datetime
    end_time: datetime
    lock: bool = True


class OptimizationResult(BaseModel):
    assigned: int
    unassigned: list[uuid.UUID]
    objective_value: float
    solver_status: str
    assignments: list[StandAssignmentOut]
