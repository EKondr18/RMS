import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.vehicle import Vehicle, VehiclePosition, GeofenceZone, GeofenceAlert
from app.schemas.vehicle import (
    VehicleCreate,
    VehicleOut,
    VehiclePositionIn,
    VehiclePositionOut,
    GeofenceZoneOut,
    GeofenceAlertOut,
    OperatorAuthRequest,
    GeofenceZoneCreate,
)
from app.services.gfm import evaluate_position, detect_impact

router = APIRouter(prefix="/api/gfm", tags=["gfm"])

MAINTENANCE_INTERVAL_HOURS = 250.0


@router.get("/vehicles", response_model=list[VehicleOut])
def list_vehicles(db: Session = Depends(get_db)):
    return db.query(Vehicle).all()


@router.post("/vehicles", response_model=VehicleOut, status_code=201)
def create_vehicle(payload: VehicleCreate, db: Session = Depends(get_db)):
    vehicle = Vehicle(**payload.model_dump())
    db.add(vehicle)
    db.commit()
    db.refresh(vehicle)
    return vehicle


@router.post("/vehicles/{vehicle_id}/authorize")
def authorize_operator(vehicle_id: uuid.UUID, payload: OperatorAuthRequest, db: Session = Depends(get_db)):
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(404, "Vehicle not found")
    vehicle.engine_locked = False
    vehicle.last_authorized_operator = payload.operator_badge
    db.commit()
    return {"status": "AUTHORIZED", "operator": payload.operator_badge}


@router.post("/vehicles/{vehicle_id}/lockout")
def lockout_vehicle(vehicle_id: uuid.UUID, db: Session = Depends(get_db)):
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(404, "Vehicle not found")
    vehicle.engine_locked = True
    db.commit()
    return {"status": "LOCKED_OUT"}


@router.post("/vehicles/{vehicle_id}/positions", response_model=VehiclePositionOut)
def report_position(vehicle_id: uuid.UUID, payload: VehiclePositionIn, db: Session = Depends(get_db)):
    vehicle = db.get(Vehicle, vehicle_id)
    if not vehicle:
        raise HTTPException(404, "Vehicle not found")
    if vehicle.engine_locked:
        raise HTTPException(403, "Vehicle engine is locked out; operator authorization required")

    timestamp = payload.timestamp or datetime.utcnow()

    last_position = (
        db.query(VehiclePosition)
        .filter(VehiclePosition.vehicle_id == vehicle_id)
        .order_by(VehiclePosition.timestamp.desc())
        .first()
    )

    position = VehiclePosition(
        vehicle_id=vehicle_id,
        timestamp=timestamp,
        x=payload.x,
        y=payload.y,
        speed_kmh=payload.speed_kmh,
    )
    db.add(position)

    zones = db.query(GeofenceZone).all()
    alerts = evaluate_position(payload.x, payload.y, payload.speed_kmh, vehicle.speed_limit_kmh, zones)

    if last_position:
        dt = (timestamp - last_position.timestamp).total_seconds()
        if detect_impact(last_position.speed_kmh, payload.speed_kmh, dt):
            alerts.append({"alert_type": "IMPACT", "zone_id": None, "details": "Critical deceleration detected"})
            vehicle.engine_locked = True

    if payload.speed_kmh == 0:
        pass  # idling detection could be added with a duration threshold in a follow-up iteration

    for alert in alerts:
        db.add(
            GeofenceAlert(
                vehicle_id=vehicle_id,
                zone_id=uuid.UUID(alert["zone_id"]) if alert["zone_id"] else None,
                timestamp=timestamp,
                alert_type=alert["alert_type"],
                details=alert["details"],
            )
        )

    vehicle.odometer_hours += 1 / 60  # approx, assuming ~1-minute reporting cadence

    db.commit()
    db.refresh(position)
    return position


@router.get("/vehicles/{vehicle_id}/positions", response_model=list[VehiclePositionOut])
def vehicle_positions(vehicle_id: uuid.UUID, limit: int = 200, db: Session = Depends(get_db)):
    return (
        db.query(VehiclePosition)
        .filter(VehiclePosition.vehicle_id == vehicle_id)
        .order_by(VehiclePosition.timestamp.desc())
        .limit(limit)
        .all()
    )


@router.get("/positions/latest")
def latest_positions(db: Session = Depends(get_db)):
    vehicles = db.query(Vehicle).all()
    result = []
    for v in vehicles:
        pos = (
            db.query(VehiclePosition)
            .filter(VehiclePosition.vehicle_id == v.id)
            .order_by(VehiclePosition.timestamp.desc())
            .first()
        )
        result.append(
            {
                "vehicle_id": str(v.id),
                "code": v.code,
                "vehicle_type": v.vehicle_type,
                "engine_locked": v.engine_locked,
                "position": (
                    {"x": pos.x, "y": pos.y, "speed_kmh": pos.speed_kmh, "timestamp": pos.timestamp}
                    if pos
                    else None
                ),
                "maintenance_due_in_hours": v.next_maintenance_hours - v.odometer_hours,
            }
        )
    return result


@router.get("/zones", response_model=list[GeofenceZoneOut])
def list_zones(db: Session = Depends(get_db)):
    return db.query(GeofenceZone).all()


@router.post("/zones", response_model=GeofenceZoneOut, status_code=201)
def create_zone(payload: GeofenceZoneCreate, db: Session = Depends(get_db)):
    zone = GeofenceZone(**payload.model_dump())
    db.add(zone)
    db.commit()
    db.refresh(zone)
    return zone


@router.get("/alerts", response_model=list[GeofenceAlertOut])
def list_alerts(limit: int = 100, db: Session = Depends(get_db)):
    return db.query(GeofenceAlert).order_by(GeofenceAlert.timestamp.desc()).limit(limit).all()
