import { useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import { ArrowUpRight, BriefcaseBusiness, Menu, Sparkles, X } from "lucide-react";

const navItems = [
  { to: "/dashboard", label: "Dashboard" },
  { to: "/upload", label: "Resume analyzer" },
  { to: "/recommendations", label: "Career matches" },
];

export default function AppLayout() {
  const [menuOpen, setMenuOpen] = useState(false);
  const location = useLocation();
  const navigate = useNavigate();
  const closeMenu = () => setMenuOpen(false);

  return (
    <>
      <header className="site-header">
        <div className="header-inner">
          <button className="brand" onClick={() => navigate("/")} aria-label="Careerly home">
            <span className="brand-mark"><BriefcaseBusiness size={19} /></span>
            <span>careerly<span className="brand-period">.</span></span>
          </button>
          <button className="mobile-menu-toggle" aria-label={menuOpen ? "Close menu" : "Open menu"} aria-expanded={menuOpen} onClick={() => setMenuOpen((open) => !open)}>
            {menuOpen ? <X size={21} /> : <Menu size={21} />}
          </button>
          <nav className={`main-nav ${menuOpen ? "main-nav-open" : ""}`}>
            {navItems.map((item) => (
              <NavLink key={item.to} to={item.to} onClick={closeMenu} className={({ isActive }) => `nav-link ${isActive ? "nav-link-active" : ""}`}>{item.label}</NavLink>
            ))}
            <div className="nav-actions">
              <NavLink className="nav-login" to="/login" onClick={closeMenu}>Log in</NavLink>
              <NavLink className="button button-dark button-small" to="/register" onClick={closeMenu}>Get started <ArrowUpRight size={15} /></NavLink>
            </div>
          </nav>
        </div>
      </header>
      {location.pathname === "/" && <div className="announcement"><Sparkles size={14} /> Your next opportunity starts with a stronger resume.</div>}
      <main><Outlet /></main>
      <footer className="site-footer">
        <div className="footer-inner">
          <span className="footer-brand">careerly<span className="brand-period">.</span></span>
          <span>Thoughtful tools for your next chapter.</span>
          <span className="footer-note">Your resume stays yours. Analysis runs locally.</span>
        </div>
      </footer>
    </>
  );
}