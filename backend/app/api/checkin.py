import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.flight import Flight
from app.models.checkin import CheckInDesk, CheckInAssignment
from app.schemas.checkin import (
    CheckInDeskCreate,
    CheckInDeskOut,
    CheckInAssignmentOut,
    CheckInOptimizationRequest,
    CheckInOptimizationResult,
)
from app.services.checkin_optimizer import (
    FlightDemand,
    CheckinOptimizationInput,
    solve_checkin_allocation,
)

router = APIRouter(prefix="/api/checkin", tags=["checkin"])


@router.get("/desks", response_model=list[CheckInDeskOut])
def list_desks(db: Session = Depends(get_db)):
    return db.query(CheckInDesk).all()


@router.post("/desks", response_model=CheckInDeskOut, status_code=201)
def create_desk(payload: CheckInDeskCreate, db: Session = Depends(get_db)):
    desk = CheckInDesk(**payload.model_dump())
    db.add(desk)
    db.commit()
    db.refresh(desk)
    return desk


@router.get("/assignments", response_model=list[CheckInAssignmentOut])
def list_assignments(db: Session = Depends(get_db)):
    return db.query(CheckInAssignment).all()


@router.post("/optimize", response_model=CheckInOptimizationResult)
def optimize_checkin(payload: CheckInOptimizationRequest, db: Session = Depends(get_db)):
    flights = (
        db.query(Flight)
        .filter(
            Flight.direction == "DEPARTURE",
            Flight.scheduled_time >= payload.window_start,
            Flight.scheduled_time <= payload.window_end,
        )
        .all()
    )
    if not flights:
        raise HTTPException(400, "No departure flights in the given window")

    desks = db.query(CheckInDesk).filter(CheckInDesk.is_active.is_(True)).all()
    if not desks:
        raise HTTPException(400, "No active check-in desks configured")

    avg_throughput = sum(d.throughput_per_hour for d in desks) / len(desks)

    demands = [
        FlightDemand(
            flight_id=str(f.id),
            scheduled_time=f.scheduled_time,
            pax_count=f.pax_count,
            open_before_minutes=payload.open_before_minutes,
            close_after_minutes=payload.close_after_minutes,
        )
        for f in flights
    ]

    opt_input = CheckinOptimizationInput(
        flights=demands,
        window_start=payload.window_start,
        window_end=payload.window_end,
        interval_minutes=payload.interval_minutes,
        desk_capacity_per_hour=round(avg_throughput),
        max_open_desks=len(desks),
        queue_penalty=payload.queue_penalty,
        desk_cost=payload.desk_cost,
        max_queue_ratio=payload.max_queue_ratio,
    )

    result = solve_checkin_allocation(opt_input)

    flight_ids = [f.id for f in flights]
    db.query(CheckInAssignment).filter(CheckInAssignment.flight_id.in_(flight_ids)).delete(
        synchronize_session=False
    )

    desk_cycle = list(desks)
    created: list[CheckInAssignment] = []
    # Round-robin assign concrete desk codes to satisfy the integer desk count per interval.
    for alloc in result.allocations:
        for n in range(alloc.desks_open):
            desk = desk_cycle[n % len(desk_cycle)]
            assignment = CheckInAssignment(
                flight_id=uuid.UUID(alloc.flight_id),
                desk_id=desk.id,
                start_time=alloc.interval_start,
                end_time=alloc.interval_end,
            )
            db.add(assignment)
            created.append(assignment)
    db.commit()
    for a in created:
        db.refresh(a)

    return CheckInOptimizationResult(
        objective_value=result.objective_value,
        solver_status=result.status,
        assignments=created,
    )
