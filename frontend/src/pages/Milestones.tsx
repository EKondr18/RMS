import { useEffect, useState } from "react";
import { Flight, FlightsAPI, MilestoneCatalogEntry, MilestoneRecord, MilestonesAPI } from "../api/client";

export default function Milestones() {
  const [flights, setFlights] = useState<Flight[]>([]);
  const [catalog, setCatalog] = useState<MilestoneCatalogEntry[]>([]);
  const [selectedFlight, setSelectedFlight] = useState<string>("");
  const [milestones, setMilestones] = useState<MilestoneRecord[]>([]);

  useEffect(() => {
    FlightsAPI.list().then((fs) => {
      setFlights(fs);
      if (fs.length) setSelectedFlight(fs[0].id);
    });
    MilestonesAPI.catalog().then(setCatalog);
  }, []);

  useEffect(() => {
    if (selectedFlight) MilestonesAPI.forFlight(selectedFlight).then(setMilestones);
  }, [selectedFlight]);

  const setNow = async (code: string) => {
    if (!selectedFlight) return;
    await MilestonesAPI.set(selectedFlight, code, new Date().toISOString());
    MilestonesAPI.forFlight(selectedFlight).then(setMilestones);
  };

  const recordFor = (code: string) => milestones.find((m) => m.code === code);

  return (
    <div>
      <h1>Контроль вех A-CDM (M1–M16)</h1>
      <select value={selectedFlight} onChange={(e) => setSelectedFlight(e.target.value)}>
        {flights.map((f) => (
          <option key={f.id} value={f.id}>{f.flight_number}</option>
        ))}
      </select>

      <ul className="milestone-list">
        {catalog.map((m) => {
          const rec = recordFor(m.code);
          return (
            <li key={m.code} className={rec ? "done" : ""}>
              <span className="milestone-code">{m.code}</span>
              <span className="milestone-name">{m.name}</span>
              <span className="milestone-time">{rec ? new Date(rec.timestamp).toLocaleTimeString() : "—"}</span>
              {!rec && <button onClick={() => setNow(m.code)}>Зафиксировать сейчас</button>}
            </li>
          );
        })}
      </ul>
    </div>
  );
}
