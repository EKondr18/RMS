import { NavLink, Route, Routes } from "react-router-dom";
import Dashboard from "./pages/Dashboard";
import Flights from "./pages/Flights";
import Stands from "./pages/Stands";
import CheckIn from "./pages/CheckIn";
import Milestones from "./pages/Milestones";
import Gfm from "./pages/Gfm";

export default function App() {
  return (
    <div className="layout">
      <header className="topbar">
        <div className="brand">RMS · Airport Resource Management</div>
        <nav>
          <NavLink to="/" end>Дашборд</NavLink>
          <NavLink to="/flights">Рейсы</NavLink>
          <NavLink to="/stands">Стоянки</NavLink>
          <NavLink to="/checkin">Стойки регистрации</NavLink>
          <NavLink to="/milestones">A-CDM</NavLink>
          <NavLink to="/gfm">Наземный флот</NavLink>
        </nav>
      </header>
      <main className="content">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/flights" element={<Flights />} />
          <Route path="/stands" element={<Stands />} />
          <Route path="/checkin" element={<CheckIn />} />
          <Route path="/milestones" element={<Milestones />} />
          <Route path="/gfm" element={<Gfm />} />
        </Routes>
      </main>
    </div>
  );
}
