import { useEffect, useState } from "react";
import { Flight, FlightsAPI, Stand, StandAssignment, StandsAPI } from "../api/client";

export default function Stands() {
  const [stands, setStands] = useState<Stand[]>([]);
  const [assignments, setAssignments] = useState<StandAssignment[]>([]);
  const [flights, setFlights] = useState<Flight[]>([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<string>("");

  const refresh = () => {
    StandsAPI.list().then(setStands);
    StandsAPI.assignments().then(setAssignments);
    FlightsAPI.list().then(setFlights);
  };

  useEffect(refresh, []);

  const flightById = (id: string) => flights.find((f) => f.id === id);

  const runOptimization = async () => {
    setLoading(true);
    setResult("");
    try {
      const res = await StandsAPI.optimize();
      setResult(
        `Статус: ${res.solver_status} · Назначено: ${res.assigned} · Не назначено: ${res.unassigned.length} · Целевая функция: ${res.objective_value.toFixed(1)}`
      );
      refresh();
    } catch (e: any) {
      setResult("Ошибка оптимизации: " + (e?.response?.data?.detail || e.message));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h1>Распределение мест стоянок (ASAP)</h1>
      <p className="hint">
        Решатель CP-SAT (OR-Tools) минимизирует Σ p_i · w_s · x_is с учетом буфера безопасности
        25 минут, совместимости по габаритам ВС и разделения МВЛ/ВВЛ.
      </p>
      <button onClick={runOptimization} disabled={loading}>
        {loading ? "Расчет..." : "Запустить оптимизацию"}
      </button>
      {result && <div className="result-banner">{result}</div>}

      <div className="timeline">
        {stands.map((s) => {
          const standAssignments = assignments.filter((a) => a.stand_id === s.id);
          return (
            <div className="timeline-row" key={s.id}>
              <div className="timeline-label">
                {s.code} <span className="muted">({s.stand_type})</span>
              </div>
              <div className="timeline-track">
                {standAssignments.map((a) => {
                  const f = flightById(a.flight_id);
                  return (
                    <div
                      key={a.id}
                      className={`timeline-block ${a.is_manual_lock ? "locked" : "optimized"}`}
                      title={`${f?.flight_number || ""} ${new Date(a.start_time).toLocaleTimeString()} - ${new Date(a.end_time).toLocaleTimeString()}`}
                    >
                      {f?.flight_number}
                    </div>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
