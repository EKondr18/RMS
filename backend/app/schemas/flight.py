import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict

from app.models.flight import FlightDirection, FlightCategory, FlightStatus


class FlightBase(BaseModel):
    flight_number: str
    airline_iata: str
    direction: FlightDirection
    category: FlightCategory = FlightCategory.DOMESTIC
    aircraft_type: str
    aircraft_reg: Optional[str] = None
    origin_iata: Optional[str] = None
    destination_iata: Optional[str] = None
    scheduled_time: datetime
    estimated_time: Optional[datetime] = None
    actual_time: Optional[datetime] = None
    pax_count: int = 0


class FlightCreate(FlightBase):
    pass


class FlightUpdate(BaseModel):
    status: Optional[FlightStatus] = None
    estimated_time: Optional[datetime] = None
    actual_time: Optional[datetime] = None
    aircraft_reg: Optional[str] = None
    pax_count: Optional[int] = None


class FlightOut(FlightBase):
    model_config = ConfigDict(from_attributes=True)
    id: uuid.UUID
    status: FlightStatus
