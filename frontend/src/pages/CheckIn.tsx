import { useEffect, useState } from "react";
import { CheckInAssignment, CheckInDesk, CheckInAPI, Flight, FlightsAPI } from "../api/client";

export default function CheckIn() {
  const [desks, setDesks] = useState<CheckInDesk[]>([]);
  const [assignments, setAssignments] = useState<CheckInAssignment[]>([]);
  const [flights, setFlights] = useState<Flight[]>([]);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState("");

  const refresh = () => {
    CheckInAPI.desks().then(setDesks);
    CheckInAPI.assignments().then(setAssignments);
    FlightsAPI.list().then(setFlights);
  };

  useEffect(refresh, []);

  const runOptimization = async () => {
    setLoading(true);
    setResult("");
    try {
      const now = new Date();
      const windowStart = new Date(now);
      windowStart.setHours(0, 0, 0, 0);
      const windowEnd = new Date(windowStart.getTime() + 24 * 3600 * 1000);
      const res = await CheckInAPI.optimize({
        window_start: windowStart.toISOString(),
        window_end: windowEnd.toISOString(),
        interval_minutes: 30,
      });
      setResult(`Статус: ${res.solver_status} · Целевая функция: ${res.objective_value.toFixed(1)}`);
      refresh();
    } catch (e: any) {
      setResult("Ошибка: " + (e?.response?.data?.detail || e.message));
    } finally {
      setLoading(false);
    }
  };

  const flightById = (id: string) => flights.find((f) => f.id === id);

  const byFlight: Record<string, CheckInAssignment[]> = {};
  for (const a of assignments) {
    byFlight[a.flight_id] = byFlight[a.flight_id] || [];
    byFlight[a.flight_id].push(a);
  }

  return (
    <div>
      <h1>Динамическое распределение стоек регистрации (DACCAP)</h1>
      <p className="hint">
        min Σ (H·I_jt + S·Desk_jt) — баланс между штрафом за очередь и стоимостью открытых стоек,
        ограничение по SLA очереди α = 0.3, всего {desks.length} активных стоек.
      </p>
      <button onClick={runOptimization} disabled={loading}>
        {loading ? "Расчет..." : "Запустить оптимизацию"}
      </button>
      {result && <div className="result-banner">{result}</div>}

      <table className="data-table">
        <thead>
          <tr>
            <th>Рейс</th>
            <th>Интервалов открытия</th>
            <th>Макс. стоек одновременно</th>
          </tr>
        </thead>
        <tbody>
          {Object.entries(byFlight).map(([flightId, items]) => {
            const f = flightById(flightId);
            const maxDesks = Math.max(
              ...Object.values(
                items.reduce<Record<string, number>>((acc, a) => {
                  acc[a.start_time] = (acc[a.start_time] || 0) + 1;
                  return acc;
                }, {})
              )
            );
            return (
              <tr key={flightId}>
                <td>{f?.flight_number || flightId}</td>
                <td>{new Set(items.map((i) => i.start_time)).size}</td>
                <td>{maxDesks}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}
