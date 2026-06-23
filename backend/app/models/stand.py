import enum
import uuid

from sqlalchemy import Column, String, DateTime, Enum, Integer, ForeignKey, Float, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class StandType(str, enum.Enum):
    CONTACT = "CONTACT"  # контактная, с телетрапом
    REMOTE = "REMOTE"  # удаленная


class Stand(Base):
    __tablename__ = "stands"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(10), nullable=False, unique=True)
    stand_type = Column(Enum(StandType), nullable=False, default=StandType.REMOTE)
    max_wingspan_m = Column(Float, nullable=False, default=36.0)
    compatible_aircraft_types = Column(String(255), nullable=False, default="")  # CSV of ICAO/IATA codes
    distance_weight = Column(Float, nullable=False, default=1.0)  # w_s: relative walking distance/cost
    supports_international = Column(Boolean, nullable=False, default=True)
    is_active = Column(Boolean, nullable=False, default=True)

    assignments = relationship("StandAssignment", back_populates="stand")


class StandAssignment(Base):
    __tablename__ = "stand_assignments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flight_id = Column(UUID(as_uuid=True), ForeignKey("flights.id"), nullable=False)
    stand_id = Column(UUID(as_uuid=True), ForeignKey("stands.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    is_optimized = Column(Boolean, nullable=False, default=False)
    is_manual_lock = Column(Boolean, nullable=False, default=False)

    flight = relationship("Flight", back_populates="stand_assignments")
    stand = relationship("Stand", back_populates="assignments")
