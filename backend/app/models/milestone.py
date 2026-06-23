import enum
import uuid

from sqlalchemy import Column, String, DateTime, Enum, ForeignKey, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.database import Base


class MilestoneCode(str, enum.Enum):
    M1_FLIGHT_PLAN_ACTIVATED = "M1"
    M2_EOBT_MINUS_2H = "M2"
    M3_TAKEOFF_OUTSTATION = "M3"
    M4_LOCAL_RADAR_UPDATE = "M4"
    M5_FINAL_APPROACH = "M5"
    M6_LANDED_ALDT = "M6"
    M7_IN_BLOCK_AIBT = "M7"
    M8_GROUND_HANDLING_STARTED = "M8"
    M9_TOBT_UPDATE = "M9"
    M10_TSAT_ISSUED = "M10"
    M11_BOARDING_STARTED = "M11"
    M12_AIRCRAFT_READY_ARDT = "M12"
    M13_STARTUP_REQUESTED = "M13"
    M14_STARTUP_APPROVED_ASAT = "M14"
    M15_OFF_BLOCK_AOBT = "M15"
    M16_TAKE_OFF_ATOT = "M16"


MILESTONE_NAMES = {
    MilestoneCode.M1_FLIGHT_PLAN_ACTIVATED: "ATC Flight Plan Activated",
    MilestoneCode.M2_EOBT_MINUS_2H: "EOBT - 2 Hours",
    MilestoneCode.M3_TAKEOFF_OUTSTATION: "Take-off from Outstation",
    MilestoneCode.M4_LOCAL_RADAR_UPDATE: "Local Radar Update",
    MilestoneCode.M5_FINAL_APPROACH: "Final Approach",
    MilestoneCode.M6_LANDED_ALDT: "Landed (ALDT)",
    MilestoneCode.M7_IN_BLOCK_AIBT: "In-Block (AIBT)",
    MilestoneCode.M8_GROUND_HANDLING_STARTED: "Ground Handling Started",
    MilestoneCode.M9_TOBT_UPDATE: "TOBT Update/Confirm",
    MilestoneCode.M10_TSAT_ISSUED: "TSAT Issued",
    MilestoneCode.M11_BOARDING_STARTED: "Boarding Started",
    MilestoneCode.M12_AIRCRAFT_READY_ARDT: "Aircraft Ready (ARDT)",
    MilestoneCode.M13_STARTUP_REQUESTED: "Start-up Requested",
    MilestoneCode.M14_STARTUP_APPROVED_ASAT: "Start-up Approved (ASAT)",
    MilestoneCode.M15_OFF_BLOCK_AOBT: "Off-Block (AOBT)",
    MilestoneCode.M16_TAKE_OFF_ATOT: "Take Off (ATOT)",
}


class Milestone(Base):
    __tablename__ = "milestones"
    __table_args__ = (UniqueConstraint("flight_id", "code", name="uq_flight_milestone"),)

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    flight_id = Column(UUID(as_uuid=True), ForeignKey("flights.id"), nullable=False)
    code = Column(Enum(MilestoneCode), nullable=False)
    timestamp = Column(DateTime, nullable=False)
    source = Column(String(50), nullable=False, default="MANUAL")

    flight = relationship("Flight", back_populates="milestones")
