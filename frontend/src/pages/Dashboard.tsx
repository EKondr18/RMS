import { useEffect, useState } from "react";
import { Flight, FlightsAPI, StandsAPI, GfmAPI } from "../api/client";

export default function Dashboard() {
  const [flights, setFlights] = useState<Flight[]>([]);
  const [standsCount, setStandsCount] = useState(0);
  const [alertsCount, setAlertsCount] = useState(0);

  useEffect(() => {
    FlightsAPI.list().then(setFlights);
    StandsAPI.list().then((s) => setStandsCount(s.length));
    GfmAPI.alerts().then((a) => setAlertsCount(a.length));
  }, []);

  const arrivals = flights.filter((f) => f.direction === "ARRIVAL").length;
  const departures = flights.filter((f) => f.direction === "DEPARTURE").length;
  const delayed = flights.filter((f) => f.estimated_time && f.estimated_time !== f.scheduled_time).length;

  return (
    <div>
      <h1>Оперативный дашборд</h1>
      <div className="card-grid">
        <Card title="Рейсов сегодня" value={flights.length} />
        <Card title="Прилеты" value={arrivals} />
        <Card title="Вылеты" value={departures} />
        <Card title="Активных стоянок" value={standsCount} />
        <Card title="Алертов GFM" value={alertsCount} />
        <Card title="Скорректированных рейсов" value={delayed} />
      </div>
    </div>
  );
}

function Card({ title, value }: { title: string; value: number }) {
  return (
    <div className="card">
      <div className="card-value">{value}</div>
      <div className="card-title">{title}</div>
    </div>
  );
}
