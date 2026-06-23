import uuid

from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class Gate(Base):
    __tablename__ = "gates"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(10), nullable=False, unique=True)
    concourse = Column(String(10), nullable=False, default="A")
    supports_international = Column(Boolean, nullable=False, default=True)
    is_active = Column(Boolean, nullable=False, default=True)

    assignments = relationship("GateAssignment", back_populates="gate")


class GateAssignment(Base):
    __tablename__ = "gate_assignments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flight_id = Column(UUID(as_uuid=True), ForeignKey("flights.id"), nullable=False)
    gate_id = Column(UUID(as_uuid=True), ForeignKey("gates.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)

    flight = relationship("Flight", back_populates="gate_assignments")
    gate = relationship("Gate", back_populates="assignments")
