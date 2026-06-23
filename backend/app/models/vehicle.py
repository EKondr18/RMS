import enum
import uuid

from sqlalchemy import Column, String, DateTime, Enum, Float, ForeignKey, Boolean, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class VehicleType(str, enum.Enum):
    TUG = "TUG"  # тягач
    FUEL_TRUCK = "FUEL_TRUCK"
    DEICING = "DEICING"
    BAGGAGE_CART = "BAGGAGE_CART"
    PASSENGER_STAIRS = "PASSENGER_STAIRS"
    GPU = "GPU"  # ground power unit
    BELT_LOADER = "BELT_LOADER"


class Vehicle(Base):
    __tablename__ = "vehicles"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(20), nullable=False, unique=True)
    vehicle_type = Column(Enum(VehicleType), nullable=False)
    speed_limit_kmh = Column(Float, nullable=False, default=20.0)
    engine_locked = Column(Boolean, nullable=False, default=False)
    last_authorized_operator = Column(String(50), nullable=True)
    odometer_hours = Column(Float, nullable=False, default=0.0)
    next_maintenance_hours = Column(Float, nullable=False, default=250.0)

    positions = relationship("VehiclePosition", back_populates="vehicle", cascade="all, delete-orphan")


class VehiclePosition(Base):
    __tablename__ = "vehicle_positions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.id"), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    x = Column(Float, nullable=False)  # local apron coordinate, meters
    y = Column(Float, nullable=False)
    speed_kmh = Column(Float, nullable=False, default=0.0)

    vehicle = relationship("Vehicle", back_populates="positions")


class GeofenceZone(Base):
    __tablename__ = "geofence_zones"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    zone_type = Column(String(20), nullable=False, default="RESTRICTED")  # RESTRICTED / SPEED_LIMIT
    polygon = Column(JSON, nullable=False)  # list of [x, y] points
    speed_limit_kmh = Column(Float, nullable=True)


class GeofenceAlert(Base):
    __tablename__ = "geofence_alerts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = Column(UUID(as_uuid=True), ForeignKey("vehicles.id"), nullable=False)
    zone_id = Column(UUID(as_uuid=True), ForeignKey("geofence_zones.id"), nullable=True)
    timestamp = Column(DateTime, nullable=False)
    alert_type = Column(String(30), nullable=False)  # SPEEDING / ZONE_INTRUSION / IMPACT / IDLING
    details = Column(String(255), nullable=True)
