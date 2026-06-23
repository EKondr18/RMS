from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.staff import Staff, ShiftAssignment
from app.schemas.staff import StaffCreate, StaffOut, ShiftAssignmentOut

router = APIRouter(prefix="/api/staff", tags=["staff"])


@router.get("", response_model=list[StaffOut])
def list_staff(db: Session = Depends(get_db)):
    return db.query(Staff).all()


@router.post("", response_model=StaffOut, status_code=201)
def create_staff(payload: StaffCreate, db: Session = Depends(get_db)):
    staff = Staff(**payload.model_dump())
    db.add(staff)
    db.commit()
    db.refresh(staff)
    return staff


@router.get("/shifts", response_model=list[ShiftAssignmentOut])
def list_shifts(db: Session = Depends(get_db)):
    return db.query(ShiftAssignment).all()
