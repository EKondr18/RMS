import enum
import uuid

from sqlalchemy import Column, String, DateTime, Enum, Integer, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class FlightDirection(str, enum.Enum):
    ARRIVAL = "ARRIVAL"
    DEPARTURE = "DEPARTURE"


class FlightCategory(str, enum.Enum):
    DOMESTIC = "DOMESTIC"  # ВВЛ
    INTERNATIONAL = "INTERNATIONAL"  # МВЛ


class FlightStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    ACTIVATED = "ACTIVATED"
    AIRBORNE = "AIRBORNE"
    LANDED = "LANDED"
    BOARDING = "BOARDING"
    DEPARTED = "DEPARTED"
    CANCELLED = "CANCELLED"
    DIVERTED = "DIVERTED"


class Flight(Base):
    __tablename__ = "flights"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flight_number = Column(String(8), nullable=False, index=True)
    airline_iata = Column(String(3), nullable=False)
    direction = Column(Enum(FlightDirection), nullable=False)
    category = Column(Enum(FlightCategory), nullable=False, default=FlightCategory.DOMESTIC)
    status = Column(Enum(FlightStatus), nullable=False, default=FlightStatus.SCHEDULED)

    aircraft_type = Column(String(8), nullable=False)
    aircraft_reg = Column(String(10), nullable=True)

    origin_iata = Column(String(3), nullable=True)
    destination_iata = Column(String(3), nullable=True)

    scheduled_time = Column(DateTime, nullable=False)  # STA/STD
    estimated_time = Column(DateTime, nullable=True)  # ETA/ETD
    actual_time = Column(DateTime, nullable=True)  # ALDT/AOBT

    pax_count = Column(Integer, nullable=False, default=0)

    linked_flight_id = Column(UUID(as_uuid=True), ForeignKey("flights.id"), nullable=True)
    linked_flight = relationship("Flight", remote_side=[id])

    milestones = relationship("Milestone", back_populates="flight", cascade="all, delete-orphan")
    stand_assignments = relationship("StandAssignment", back_populates="flight", cascade="all, delete-orphan")
    gate_assignments = relationship("GateAssignment", back_populates="flight", cascade="all, delete-orphan")
    checkin_assignments = relationship("CheckInAssignment", back_populates="flight", cascade="all, delete-orphan")
