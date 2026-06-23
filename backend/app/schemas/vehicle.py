import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.vehicle import VehicleType


class VehicleBase(BaseModel):
    code: str
    vehicle_type: VehicleType
    speed_limit_kmh: float = 20.0


class VehicleCreate(VehicleBase):
    pass


class VehicleOut(VehicleBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    engine_locked: bool
    odometer_hours: float
    next_maintenance_hours: float


class VehiclePositionIn(BaseModel):
    x: float
    y: float
    speed_kmh: float
    timestamp: Optional[datetime] = None


class VehiclePositionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    vehicle_id: uuid.UUID
    timestamp: datetime
    x: float
    y: float
    speed_kmh: float


class GeofenceZoneOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    name: str
    zone_type: str
    polygon: list
    speed_limit_kmh: Optional[float] = None


class GeofenceAlertOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    vehicle_id: uuid.UUID
    zone_id: Optional[uuid.UUID] = None
    timestamp: datetime
    alert_type: str
    details: Optional[str] = None


class OperatorAuthRequest(BaseModel):
    operator_badge: str


class GeofenceZoneCreate(BaseModel):
    name: str
    zone_type: str
    polygon: list[list[float]]
    speed_limit_kmh: Optional[float] = None
