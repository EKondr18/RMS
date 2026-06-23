from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.gate import Gate
from app.schemas.gate import GateCreate, GateOut

router = APIRouter(prefix="/api/gates", tags=["gates"])


@router.get("", response_model=list[GateOut])
def list_gates(db: Session = Depends(get_db)):
    return db.query(Gate).all()


@router.post("", response_model=GateOut, status_code=201)
def create_gate(payload: GateCreate, db: Session = Depends(get_db)):
    gate = Gate(**payload.model_dump())
    db.add(gate)
    db.commit()
    db.refresh(gate)
    return gate
