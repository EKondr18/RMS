import { useEffect, useState } from "react";
import { GeofenceAlert, GfmAPI, VehicleLatest } from "../api/client";

const SCALE = 1.5;

export default function Gfm() {
  const [vehicles, setVehicles] = useState<VehicleLatest[]>([]);
  const [alerts, setAlerts] = useState<GeofenceAlert[]>([]);

  useEffect(() => {
    const load = () => {
      GfmAPI.latest().then(setVehicles);
      GfmAPI.alerts().then(setAlerts);
    };
    load();
    const interval = setInterval(load, 5000);
    return () => clearInterval(interval);
  }, []);

  return (
    <div>
      <h1>Мониторинг наземного флота (GFM)</h1>
      <p className="hint">
        Позиционирование GPS/ГЛОНАСС + BLE, геозоны, контроль скорости, авторизация оператора по RFID/iButton.
      </p>
      <div className="gfm-layout">
        <div className="gfm-map">
          <svg viewBox="0 0 330 230" className="apron-svg">
            <rect x={0} y={0} width={300 * SCALE / SCALE} height={150} fill="#0b1e33" />
            <rect x={180} y={0} width={40} height={150} fill="#4a1414" opacity={0.6} />
            <text x={185} y={20} fill="#fff" fontSize={8}>RWY SAFETY</text>
            {vehicles.map((v) =>
              v.position ? (
                <g key={v.vehicle_id}>
                  <circle
                    cx={v.position.x}
                    cy={v.position.y}
                    r={4}
                    fill={v.engine_locked ? "#e74c3c" : "#2ecc71"}
                  />
                  <text x={v.position.x + 6} y={v.position.y + 3} fontSize={7} fill="#fff">
                    {v.code}
                  </text>
                </g>
              ) : null
            )}
          </svg>
        </div>
        <div className="gfm-panel">
          <h3>Парк техники</h3>
          <table className="data-table">
            <thead>
              <tr><th>Машина</th><th>Тип</th><th>ТО через</th><th>Двигатель</th></tr>
            </thead>
            <tbody>
              {vehicles.map((v) => (
                <tr key={v.vehicle_id}>
                  <td>{v.code}</td>
                  <td>{v.vehicle_type}</td>
                  <td>{v.maintenance_due_in_hours.toFixed(0)} ч</td>
                  <td>{v.engine_locked ? "Заблокирован" : "ОК"}</td>
                </tr>
              ))}
            </tbody>
          </table>

          <h3>Последние алерты</h3>
          <ul className="alert-list">
            {alerts.slice(0, 15).map((a) => (
              <li key={a.id} className={`alert-${a.alert_type.toLowerCase()}`}>
                <strong>{a.alert_type}</strong> — {a.details} ({new Date(a.timestamp).toLocaleTimeString()})
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
