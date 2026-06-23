import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.flight import Flight
from app.schemas.flight import FlightCreate, FlightOut, FlightUpdate

router = APIRouter(prefix="/api/flights", tags=["flights"])


@router.get("", response_model=list[FlightOut])
def list_flights(db: Session = Depends(get_db)):
    return db.query(Flight).order_by(Flight.scheduled_time).all()


@router.post("", response_model=FlightOut, status_code=201)
def create_flight(payload: FlightCreate, db: Session = Depends(get_db)):
    flight = Flight(**payload.model_dump())
    db.add(flight)
    db.commit()
    db.refresh(flight)
    return flight


@router.get("/{flight_id}", response_model=FlightOut)
def get_flight(flight_id: uuid.UUID, db: Session = Depends(get_db)):
    flight = db.get(Flight, flight_id)
    if not flight:
        raise HTTPException(404, "Flight not found")
    return flight


@router.patch("/{flight_id}", response_model=FlightOut)
def update_flight(flight_id: uuid.UUID, payload: FlightUpdate, db: Session = Depends(get_db)):
    flight = db.get(Flight, flight_id)
    if not flight:
        raise HTTPException(404, "Flight not found")
    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(flight, field, value)
    db.commit()
    db.refresh(flight)
    return flight


@router.delete("/{flight_id}", status_code=204)
def delete_flight(flight_id: uuid.UUID, db: Session = Depends(get_db)):
    flight = db.get(Flight, flight_id)
    if not flight:
        raise HTTPException(404, "Flight not found")
    db.delete(flight)
    db.commit()
