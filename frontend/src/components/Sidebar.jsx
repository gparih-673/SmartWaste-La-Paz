import { NavLink } from "react-router-dom";
import logo from "../assets/logo.png";

function Sidebar() {
  return (
    <aside className="sidebar">

      <div className="logo-container">
        <img
          src={logo}
          alt="Ch'uwa"
          className="logo"
        />
      </div>

      <nav>
        <NavLink to="/" className={({ isActive }) => (isActive ? "active" : "")}>
        Dashboard
        </NavLink>

        <NavLink to="/map" className={({ isActive }) => (isActive ? "active" : "")}>
          Mapa
        </NavLink>

        <NavLink to="/complaints" className={({ isActive }) => (isActive ? "active" : "")}>
          Quejas QR
        </NavLink>

        <NavLink to="/reports" className={({ isActive }) => (isActive ? "active" : "")}>
          Reportes
        </NavLink>
      </nav>

    </aside>
  );
}

export default Sidebar;