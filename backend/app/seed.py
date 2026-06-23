"""
Generates a demo airport configuration and a one-day flight schedule so the
RMS UI is immediately usable after `docker compose up`.

Run with: python -m app.seed
"""
import random
from datetime import datetime, timedelta

from passlib.context import CryptContext

from app.database import Base, engine, SessionLocal
from app.models.flight import Flight, FlightDirection, FlightCategory
from app.models.stand import Stand, StandType
from app.models.gate import Gate
from app.models.checkin import CheckInDesk
from app.models.vehicle import Vehicle, VehicleType, GeofenceZone
from app.models.staff import Staff
from app.models.user import User

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

AIRCRAFT_TYPES = ["A320", "A321", "B738", "SU95", "A319", "B77W"]
AIRLINES = ["SU", "S7", "U6", "DP", "FV"]
DOMESTIC_CITIES = ["LED", "AER", "KZN", "SVX", "OVB", "ROV"]
INTL_CITIES = ["IST", "DXB", "TBS", "EVN", "GYD"]


def seed():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if db.query(Stand).first():
            print("Demo data already present, skipping seed.")
            return

        # --- Stands ---
        stands = []
        for i in range(1, 11):
            stand = Stand(
                code=f"S{i:02d}",
                stand_type=StandType.CONTACT if i <= 6 else StandType.REMOTE,
                max_wingspan_m=36.0 if i % 3 else 65.0,
                compatible_aircraft_types="" if i % 3 else "B77W",
                distance_weight=1.0 + i * 0.15,
                supports_international=(i % 2 == 0),
            )
            db.add(stand)
            stands.append(stand)

        # --- Gates ---
        for i in range(1, 9):
            db.add(Gate(code=f"G{i}", concourse="A" if i <= 4 else "B", supports_international=(i % 2 == 0)))

        # --- Check-in desks ---
        for i in range(1, 21):
            db.add(CheckInDesk(code=f"D{i:02d}", zone="1" if i <= 10 else "2", throughput_per_hour=40))

        # --- Vehicles ---
        zone_coords = [[0, 0], [200, 0], [200, 150], [0, 150]]
        for vtype, count in [
            (VehicleType.TUG, 4),
            (VehicleType.FUEL_TRUCK, 3),
            (VehicleType.GPU, 4),
            (VehicleType.BELT_LOADER, 3),
            (VehicleType.PASSENGER_STAIRS, 2),
            (VehicleType.DEICING, 2),
        ]:
            for i in range(1, count + 1):
                db.add(
                    Vehicle(
                        code=f"{vtype.value[:3]}-{i:02d}",
                        vehicle_type=vtype,
                        speed_limit_kmh=20.0 if vtype != VehicleType.PASSENGER_STAIRS else 10.0,
                    )
                )

        db.add(
            GeofenceZone(
                name="Runway Safety Area",
                zone_type="RESTRICTED",
                polygon=[[180, 0], [220, 0], [220, 150], [180, 150]],
            )
        )
        db.add(
            GeofenceZone(
                name="Apron Zone 1 Speed Limit",
                zone_type="SPEED_LIMIT",
                polygon=zone_coords,
                speed_limit_kmh=20.0,
            )
        )

        # --- Staff ---
        for i in range(1, 16):
            db.add(
                Staff(
                    full_name=f"Сотрудник {i}",
                    role=random.choice(["RAMP_AGENT", "DISPATCHER", "TECHNICIAN"]),
                    qualifications=random.choice(["A320,B738", "B77W", "SU95,A320"]),
                )
            )

        # --- Default user ---
        db.add(
            User(
                username="admin",
                hashed_password=pwd_context.hash("admin123"),
                role="ADMIN",
            )
        )

        db.commit()

        # --- Flight schedule for "today" ---
        today = datetime.utcnow().replace(hour=4, minute=0, second=0, microsecond=0)
        for i in range(60):
            direction = FlightDirection.ARRIVAL if i % 2 == 0 else FlightDirection.DEPARTURE
            is_intl = random.random() < 0.35
            airline = random.choice(AIRLINES)
            sched = today + timedelta(minutes=i * 18 + random.randint(-5, 5))
            flight = Flight(
                flight_number=f"{airline}{1000 + i}",
                airline_iata=airline,
                direction=direction,
                category=FlightCategory.INTERNATIONAL if is_intl else FlightCategory.DOMESTIC,
                aircraft_type=random.choice(AIRCRAFT_TYPES),
                origin_iata=("VKO" if direction == FlightDirection.DEPARTURE else random.choice(INTL_CITIES if is_intl else DOMESTIC_CITIES)),
                destination_iata=("VKO" if direction == FlightDirection.ARRIVAL else random.choice(INTL_CITIES if is_intl else DOMESTIC_CITIES)),
                scheduled_time=sched,
                pax_count=random.randint(80, 180),
            )
            db.add(flight)

        db.commit()
        print("Seed complete: 10 stands, 8 gates, 20 desks, 18 vehicles, 15 staff, 60 flights, user admin/admin123")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
