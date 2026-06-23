from datetime import datetime, timedelta

from app.services.stand_optimizer import FlightWindow, StandResource, solve_stand_assignment


def test_basic_non_overlapping_assignment():
    base = datetime(2026, 1, 1, 8, 0)
    flights = [
        FlightWindow("f1", base, base + timedelta(minutes=60), 150, "A320", False),
        FlightWindow("f2", base + timedelta(hours=2), base + timedelta(hours=3), 100, "A320", False),
    ]
    stands = [StandResource("s1", "S1", 1.0, set(), True)]

    result = solve_stand_assignment(flights, stands)

    assert result.status in ("OPTIMAL", "FEASIBLE")
    assert len(result.assignments) == 2
    assert not result.unassigned_flight_ids


def test_overlapping_flights_require_separate_stands():
    base = datetime(2026, 1, 1, 8, 0)
    flights = [
        FlightWindow("f1", base, base + timedelta(minutes=60), 150, "A320", False),
        FlightWindow("f2", base + timedelta(minutes=10), base + timedelta(minutes=70), 100, "A320", False),
    ]
    stands = [StandResource("s1", "S1", 1.0, set(), True)]

    result = solve_stand_assignment(flights, stands)

    # only one stand available -> exactly one of the two overlapping flights can be assigned
    assert len(result.assignments) == 1
    assert len(result.unassigned_flight_ids) == 1


def test_international_compatibility_constraint():
    base = datetime(2026, 1, 1, 8, 0)
    flights = [FlightWindow("f1", base, base + timedelta(minutes=60), 150, "A320", True)]
    stands = [StandResource("s1", "S1", 1.0, set(), False)]  # not international-capable

    result = solve_stand_assignment(flights, stands)

    assert result.unassigned_flight_ids == ["f1"]
