"""
Airport Stand Assignment Problem (ASAP) solver.

Implements the formalization described in the RMS design document:
  min Z = sum_i sum_s p_i * w_s * x_is
  s.t.
    sum_s x_is = 1                                 for every flight i
    x_is + x_ks <= 1   for overlapping (i, k) on s  (with buffer delta)
    x_is = 0 for s not compatible with flight i
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

from ortools.sat.python import cp_model

BUFFER_MINUTES_DEFAULT = 25  # Vnukovo-style technological buffer (delta)


@dataclass
class FlightWindow:
    flight_id: str
    start: datetime  # in-block / on-stand start time
    end: datetime  # off-block / on-stand end time
    pax: int
    aircraft_type: str
    requires_international: bool


@dataclass
class StandResource:
    stand_id: str
    code: str
    distance_weight: float
    compatible_aircraft_types: set[str]  # empty set == compatible with everything
    supports_international: bool


@dataclass
class StandAssignmentSolution:
    flight_id: str
    stand_id: str


@dataclass
class StandOptimizationOutput:
    assignments: list[StandAssignmentSolution]
    unassigned_flight_ids: list[str]
    objective_value: float
    status: str


def _is_compatible(flight: FlightWindow, stand: StandResource) -> bool:
    if flight.requires_international and not stand.supports_international:
        return False
    if stand.compatible_aircraft_types and flight.aircraft_type not in stand.compatible_aircraft_types:
        return False
    return True


def _overlaps(a: FlightWindow, b: FlightWindow, buffer_minutes: int) -> bool:
    buf = timedelta(minutes=buffer_minutes)
    return a.start < (b.end + buf) and b.start < (a.end + buf)


def solve_stand_assignment(
    flights: list[FlightWindow],
    stands: list[StandResource],
    buffer_minutes: int = BUFFER_MINUTES_DEFAULT,
    time_limit_seconds: float = 10.0,
) -> StandOptimizationOutput:
    model = cp_model.CpModel()

    x: dict[tuple[str, str], cp_model.IntVar] = {}
    flight_compatible_stands: dict[str, list[StandResource]] = {}

    for f in flights:
        compatible = [s for s in stands if _is_compatible(f, s)]
        flight_compatible_stands[f.flight_id] = compatible
        for s in compatible:
            x[(f.flight_id, s.stand_id)] = model.NewBoolVar(f"x_{f.flight_id}_{s.stand_id}")

    # Each flight assigned to at most one stand (allow infeasible flights to remain unassigned
    # rather than making the whole model infeasible).
    assigned_var: dict[str, cp_model.IntVar] = {}
    for f in flights:
        compatible = flight_compatible_stands[f.flight_id]
        assigned = model.NewBoolVar(f"assigned_{f.flight_id}")
        assigned_var[f.flight_id] = assigned
        if compatible:
            model.Add(sum(x[(f.flight_id, s.stand_id)] for s in compatible) == assigned)
        else:
            model.Add(assigned == 0)

    # No two overlapping flights (within buffer) share the same stand.
    for s in stands:
        relevant = [f for f in flights if s in flight_compatible_stands[f.flight_id]]
        for i in range(len(relevant)):
            for j in range(i + 1, len(relevant)):
                a, b = relevant[i], relevant[j]
                if _overlaps(a, b, buffer_minutes):
                    model.Add(x[(a.flight_id, s.stand_id)] + x[(b.flight_id, s.stand_id)] <= 1)

    # Objective: maximize assigned flights (primary), minimize weighted pax*distance cost (secondary).
    scale = 1000
    cost_terms = []
    for f in flights:
        for s in flight_compatible_stands[f.flight_id]:
            weight = int(round(f.pax * s.distance_weight * scale))
            cost_terms.append(weight * x[(f.flight_id, s.stand_id)])

    unassigned_penalty = 10**7
    objective = sum(cost_terms) + unassigned_penalty * sum(
        (1 - assigned_var[f.flight_id]) for f in flights
    )
    model.Minimize(objective)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit_seconds
    solver.parameters.num_search_workers = 8
    status = solver.Solve(model)

    status_name = solver.StatusName(status)
    assignments: list[StandAssignmentSolution] = []
    unassigned: list[str] = []

    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        for f in flights:
            found = False
            for s in flight_compatible_stands[f.flight_id]:
                if solver.Value(x[(f.flight_id, s.stand_id)]) == 1:
                    assignments.append(StandAssignmentSolution(flight_id=f.flight_id, stand_id=s.stand_id))
                    found = True
                    break
            if not found:
                unassigned.append(f.flight_id)
        objective_value = solver.ObjectiveValue() / scale
    else:
        unassigned = [f.flight_id for f in flights]
        objective_value = float("inf")

    return StandOptimizationOutput(
        assignments=assignments,
        unassigned_flight_ids=unassigned,
        objective_value=objective_value,
        status=status_name,
    )
