import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.flight import Flight, FlightStatus
from app.models.milestone import Milestone, MilestoneCode, MILESTONE_NAMES
from app.schemas.milestone import MilestoneSet, MilestoneOut

router = APIRouter(prefix="/api/flights/{flight_id}/milestones", tags=["milestones"])
catalog_router = APIRouter(prefix="/api/milestones", tags=["milestones"])

# Maps a milestone, once recorded, to the resulting flight status (A-CDM driven status engine).
MILESTONE_STATUS_MAP = {
    MilestoneCode.M1_FLIGHT_PLAN_ACTIVATED: FlightStatus.ACTIVATED,
    MilestoneCode.M3_TAKEOFF_OUTSTATION: FlightStatus.AIRBORNE,
    MilestoneCode.M6_LANDED_ALDT: FlightStatus.LANDED,
    MilestoneCode.M11_BOARDING_STARTED: FlightStatus.BOARDING,
    MilestoneCode.M16_TAKE_OFF_ATOT: FlightStatus.DEPARTED,
}


@router.get("", response_model=list[MilestoneOut])
def list_milestones(flight_id: uuid.UUID, db: Session = Depends(get_db)):
    flight = db.get(Flight, flight_id)
    if not flight:
        raise HTTPException(404, "Flight not found")
    return (
        db.query(Milestone)
        .filter(Milestone.flight_id == flight_id)
        .order_by(Milestone.timestamp)
        .all()
    )


@router.put("", response_model=MilestoneOut)
def set_milestone(flight_id: uuid.UUID, payload: MilestoneSet, db: Session = Depends(get_db)):
    flight = db.get(Flight, flight_id)
    if not flight:
        raise HTTPException(404, "Flight not found")

    existing = (
        db.query(Milestone)
        .filter(Milestone.flight_id == flight_id, Milestone.code == payload.code)
        .first()
    )
    if existing:
        existing.timestamp = payload.timestamp
        existing.source = payload.source
        milestone = existing
    else:
        milestone = Milestone(
            flight_id=flight_id,
            code=payload.code,
            timestamp=payload.timestamp,
            source=payload.source,
        )
        db.add(milestone)

    new_status = MILESTONE_STATUS_MAP.get(payload.code)
    if new_status:
        flight.status = new_status
    if payload.code == MilestoneCode.M6_LANDED_ALDT:
        flight.actual_time = payload.timestamp
    if payload.code == MilestoneCode.M15_OFF_BLOCK_AOBT:
        flight.actual_time = payload.timestamp

    db.commit()
    db.refresh(milestone)
    return milestone


@catalog_router.get("/catalog")
def milestone_catalog():
    return [{"code": code.value, "name": name} for code, name in MILESTONE_NAMES.items()]
