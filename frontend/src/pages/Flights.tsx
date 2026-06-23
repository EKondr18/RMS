import { useEffect, useState } from "react";
import { Flight, FlightsAPI } from "../api/client";

export default function Flights() {
  const [flights, setFlights] = useState<Flight[]>([]);
  const [filter, setFilter] = useState<"ALL" | "ARRIVAL" | "DEPARTURE">("ALL");

  useEffect(() => {
    FlightsAPI.list().then(setFlights);
  }, []);

  const visible = flights.filter((f) => filter === "ALL" || f.direction === filter);

  return (
    <div>
      <h1>Суточный план полетов</h1>
      <div className="toolbar">
        <button onClick={() => setFilter("ALL")} className={filter === "ALL" ? "active" : ""}>Все</button>
        <button onClick={() => setFilter("ARRIVAL")} className={filter === "ARRIVAL" ? "active" : ""}>Прилеты</button>
        <button onClick={() => setFilter("DEPARTURE")} className={filter === "DEPARTURE" ? "active" : ""}>Вылеты</button>
      </div>
      <table className="data-table">
        <thead>
          <tr>
            <th>Рейс</th>
            <th>Напр.</th>
            <th>Категория</th>
            <th>Тип ВС</th>
            <th>Расписание</th>
            <th>Статус</th>
            <th>Pax</th>
          </tr>
        </thead>
        <tbody>
          {visible.map((f) => (
            <tr key={f.id}>
              <td>{f.flight_number}</td>
              <td>{f.direction === "ARRIVAL" ? "↓ Прилет" : "↑ Вылет"}</td>
              <td>{f.category === "INTERNATIONAL" ? "МВЛ" : "ВВЛ"}</td>
              <td>{f.aircraft_type}</td>
              <td>{new Date(f.scheduled_time).toLocaleString("ru-RU")}</td>
              <td><span className={`status-badge status-${f.status.toLowerCase()}`}>{f.status}</span></td>
              <td>{f.pax_count}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
