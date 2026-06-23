import uuid

from sqlalchemy import Column, String, DateTime, ForeignKey, Boolean, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class CheckInDesk(Base):
    __tablename__ = "checkin_desks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    code = Column(String(10), nullable=False, unique=True)
    zone = Column(String(10), nullable=False, default="1")
    throughput_per_hour = Column(Integer, nullable=False, default=40)  # c_desk
    is_active = Column(Boolean, nullable=False, default=True)

    assignments = relationship("CheckInAssignment", back_populates="desk")


class CheckInAssignment(Base):
    __tablename__ = "checkin_assignments"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flight_id = Column(UUID(as_uuid=True), ForeignKey("flights.id"), nullable=False)
    desk_id = Column(UUID(as_uuid=True), ForeignKey("checkin_desks.id"), nullable=False)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)

    flight = relationship("Flight", back_populates="checkin_assignments")
    desk = relationship("CheckInDesk", back_populates="assignments")
