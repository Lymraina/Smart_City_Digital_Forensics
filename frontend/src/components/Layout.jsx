import React from 'react';
import { Link, NavLink } from 'react-router-dom';

const navItems = [
  { to: '/', label: 'Dashboard' },
  { to: '/attacks', label: 'Attack Monitoring' },
  { to: '/privacy', label: 'Privacy Dashboard' },
  { to: '/metrics', label: 'Model Metrics' },
  { to: '/devices', label: 'Device View' },
];

function Layout({ children, onTrain, training }) {
  return (
    <div className="app-shell">
      <aside className="sidebar">
        <Link to="/" className="brand">
          <span className="brand-badge">FL</span>
          <div>
            <h1>Smart City IDS</h1>
            <p>Privacy-preserving cyberattack detection</p>
          </div>
        </Link>

        <nav className="nav-list">
          {navItems.map((item) => (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) => `nav-item${isActive ? ' active' : ''}`}
            >
              {item.label}
            </NavLink>
          ))}
        </nav>

        <button type="button" className="train-button" onClick={onTrain} disabled={training}>
          {training ? 'Training...' : 'Run Federated Training'}
        </button>
      </aside>

      <main className="main-content">{children}</main>
    </div>
  );
}

export default Layout;
