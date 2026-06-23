import uuid
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.flight import Flight, FlightCategory
from app.models.stand import Stand, StandAssignment
from app.schemas.stand import (
    StandCreate,
    StandOut,
    StandAssignmentOut,
    StandAssignmentManual,
    OptimizationResult,
)
from app.services.stand_optimizer import (
    FlightWindow,
    StandResource,
    solve_stand_assignment,
)

router = APIRouter(prefix="/api/stands", tags=["stands"])

TURNAROUND_DEFAULT_MINUTES = 60
REMOTE_STAND_TIME_LIMIT_HOURS = 6


@router.get("", response_model=list[StandOut])
def list_stands(db: Session = Depends(get_db)):
    return db.query(Stand).all()


@router.post("", response_model=StandOut, status_code=201)
def create_stand(payload: StandCreate, db: Session = Depends(get_db)):
    stand = Stand(**payload.model_dump())
    db.add(stand)
    db.commit()
    db.refresh(stand)
    return stand


@router.get("/assignments", response_model=list[StandAssignmentOut])
def list_assignments(db: Session = Depends(get_db)):
    return db.query(StandAssignment).all()


@router.post("/assignments/manual", response_model=StandAssignmentOut)
def manual_assignment(payload: StandAssignmentManual, db: Session = Depends(get_db)):
    existing = (
        db.query(StandAssignment)
        .filter(StandAssignment.flight_id == payload.flight_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.flush()
    assignment = StandAssignment(
        flight_id=payload.flight_id,
        stand_id=payload.stand_id,
        start_time=payload.start_time,
        end_time=payload.end_time,
        is_optimized=False,
        is_manual_lock=payload.lock,
    )
    db.add(assignment)
    db.commit()
    db.refresh(assignment)
    return assignment


def _flight_window(flight: Flight) -> FlightWindow:
    start = flight.actual_time or flight.estimated_time or flight.scheduled_time
    end = start + timedelta(minutes=TURNAROUND_DEFAULT_MINUTES)
    return FlightWindow(
        flight_id=str(flight.id),
        start=start,
        end=end,
        pax=flight.pax_count,
        aircraft_type=flight.aircraft_type,
        requires_international=flight.category == FlightCategory.INTERNATIONAL,
    )


@router.post("/optimize", response_model=OptimizationResult)
def optimize_stands(
    window_start: datetime | None = None,
    window_end: datetime | None = None,
    buffer_minutes: int = 25,
    db: Session = Depends(get_db),
):
    query = db.query(Flight)
    if window_start:
        query = query.filter(Flight.scheduled_time >= window_start)
    if window_end:
        query = query.filter(Flight.scheduled_time <= window_end)
    flights = query.all()

    locked_flight_ids = {
        a.flight_id
        for a in db.query(StandAssignment).filter(StandAssignment.is_manual_lock.is_(True)).all()
    }
    optimizable_flights = [f for f in flights if f.id not in locked_flight_ids]

    stands = db.query(Stand).filter(Stand.is_active.is_(True)).all()
    if not stands:
        raise HTTPException(400, "No active stands configured")

    flight_windows = [_flight_window(f) for f in optimizable_flights]
    stand_resources = [
        StandResource(
            stand_id=str(s.id),
            code=s.code,
            distance_weight=s.distance_weight,
            compatible_aircraft_types=(
                set(t.strip() for t in s.compatible_aircraft_types.split(",") if t.strip())
            ),
            supports_international=s.supports_international,
        )
        for s in stands
    ]

    result = solve_stand_assignment(flight_windows, stand_resources, buffer_minutes=buffer_minutes)

    # Persist: clear previous non-locked optimized assignments for these flights, then write new ones.
    flight_ids = [f.id for f in optimizable_flights]
    db.query(StandAssignment).filter(
        StandAssignment.flight_id.in_(flight_ids),
        StandAssignment.is_manual_lock.is_(False),
    ).delete(synchronize_session=False)

    flight_by_id = {str(f.id): f for f in optimizable_flights}
    created: list[StandAssignment] = []
    for a in result.assignments:
        f = flight_by_id[a.flight_id]
        window = _flight_window(f)
        assignment = StandAssignment(
            flight_id=uuid.UUID(a.flight_id),
            stand_id=uuid.UUID(a.stand_id),
            start_time=window.start,
            end_time=window.end,
            is_optimized=True,
            is_manual_lock=False,
        )
        db.add(assignment)
        created.append(assignment)
    db.commit()
    for a in created:
        db.refresh(a)

    return OptimizationResult(
        assigned=len(result.assignments),
        unassigned=[uuid.UUID(fid) for fid in result.unassigned_flight_ids],
        objective_value=result.objective_value,
        solver_status=result.status,
        assignments=created,
    )
