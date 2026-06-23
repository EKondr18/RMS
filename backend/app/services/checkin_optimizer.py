"""
Dynamic Check-in Desk Allocation (ACCAP/DACCAP).

min W = sum_t sum_j ( H * I_jt + S * Desk_jt )
s.t.
  I_jt = I_j,t-1 + d_jt - q_jt
  q_jt <= c_desk * Desk_jt
  I_jt <= alpha * (d_jt + I_j,t-1)
  sum_j Desk_jt <= C_max
"""
import math
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from ortools.sat.python import cp_model


@dataclass
class FlightDemand:
    flight_id: str
    scheduled_time: datetime
    pax_count: int
    open_before_minutes: int = 120
    close_after_minutes: int = 30


@dataclass
class CheckinOptimizationInput:
    flights: list[FlightDemand]
    window_start: datetime
    window_end: datetime
    interval_minutes: int = 30
    desk_capacity_per_hour: int = 40
    max_open_desks: int = 20
    queue_penalty: float = 1.0
    desk_cost: float = 0.2
    max_queue_ratio: float = 0.3


@dataclass
class DeskAllocation:
    flight_id: str
    interval_index: int
    interval_start: datetime
    interval_end: datetime
    desks_open: int


@dataclass
class CheckinOptimizationOutput:
    allocations: list[DeskAllocation]
    objective_value: float
    status: str


def _build_demand_profile(flight: FlightDemand, intervals: list[datetime], interval_minutes: int) -> list[int]:
    """Distribute passengers across the open window using a triangular arrival profile."""
    open_time = flight.scheduled_time - timedelta(minutes=flight.open_before_minutes)
    close_time = flight.scheduled_time - timedelta(minutes=10)
    active_idx = [
        idx for idx, t in enumerate(intervals)
        if open_time <= t < close_time
    ]
    demand = [0] * len(intervals)
    if not active_idx:
        return demand
    # Weight arrivals more heavily as departure approaches (triangular skew).
    weights = [(i + 1) for i in range(len(active_idx))]
    total_weight = sum(weights)
    remaining = flight.pax_count
    for pos, idx in enumerate(active_idx):
        share = round(flight.pax_count * weights[pos] / total_weight)
        share = min(share, remaining)
        demand[idx] = share
        remaining -= share
    if remaining > 0 and active_idx:
        demand[active_idx[-1]] += remaining
    return demand


def solve_checkin_allocation(data: CheckinOptimizationInput, time_limit_seconds: float = 10.0) -> CheckinOptimizationOutput:
    interval_count = math.ceil((data.window_end - data.window_start).total_seconds() / 60 / data.interval_minutes)
    intervals = [data.window_start + timedelta(minutes=i * data.interval_minutes) for i in range(interval_count)]
    c_desk = max(1, round(data.desk_capacity_per_hour * data.interval_minutes / 60))

    demand: dict[str, list[int]] = {
        f.flight_id: _build_demand_profile(f, intervals, data.interval_minutes) for f in data.flights
    }

    model = cp_model.CpModel()
    scale = 100

    desk_vars: dict[tuple[str, int], cp_model.IntVar] = {}
    queue_vars: dict[tuple[str, int], cp_model.IntVar] = {}
    serve_vars: dict[tuple[str, int], cp_model.IntVar] = {}

    max_pax = max((f.pax_count for f in data.flights), default=0) + 10

    for f in data.flights:
        for t in range(interval_count):
            desk_vars[(f.flight_id, t)] = model.NewIntVar(0, data.max_open_desks, f"desk_{f.flight_id}_{t}")
            queue_vars[(f.flight_id, t)] = model.NewIntVar(0, max_pax * 5, f"queue_{f.flight_id}_{t}")
            serve_vars[(f.flight_id, t)] = model.NewIntVar(0, max_pax * 5, f"serve_{f.flight_id}_{t}")

    for f in data.flights:
        prev_queue = 0
        for t in range(interval_count):
            d_jt = demand[f.flight_id][t]
            q = queue_vars[(f.flight_id, t)]
            serve = serve_vars[(f.flight_id, t)]
            desk = desk_vars[(f.flight_id, t)]

            if isinstance(prev_queue, int):
                model.Add(q == prev_queue + d_jt - serve)
            else:
                model.Add(q == prev_queue + d_jt - serve)

            model.Add(serve <= c_desk * desk)
            model.Add(serve <= prev_queue + d_jt)

            inflow = prev_queue + d_jt if isinstance(prev_queue, int) else None
            # alpha constraint: I_jt <= alpha * (d_jt + I_j,t-1)
            rhs_scaled = round(data.max_queue_ratio * scale)
            if isinstance(prev_queue, int):
                model.Add(q * scale <= rhs_scaled * (d_jt + prev_queue))
            prev_queue = q

    for t in range(interval_count):
        model.Add(sum(desk_vars[(f.flight_id, t)] for f in data.flights) <= data.max_open_desks)

    objective_terms = []
    for f in data.flights:
        for t in range(interval_count):
            objective_terms.append(round(data.queue_penalty * scale) * queue_vars[(f.flight_id, t)])
            objective_terms.append(round(data.desk_cost * scale) * desk_vars[(f.flight_id, t)])
    model.Minimize(sum(objective_terms))

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = time_limit_seconds
    solver.parameters.num_search_workers = 8
    status = solver.Solve(model)

    allocations: list[DeskAllocation] = []
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        for f in data.flights:
            for t in range(interval_count):
                desks = solver.Value(desk_vars[(f.flight_id, t)])
                if desks > 0:
                    allocations.append(
                        DeskAllocation(
                            flight_id=f.flight_id,
                            interval_index=t,
                            interval_start=intervals[t],
                            interval_end=intervals[t] + timedelta(minutes=data.interval_minutes),
                            desks_open=desks,
                        )
                    )
        objective_value = solver.ObjectiveValue() / scale
    else:
        objective_value = float("inf")

    return CheckinOptimizationOutput(
        allocations=allocations,
        objective_value=objective_value,
        status=solver.StatusName(status),
    )
