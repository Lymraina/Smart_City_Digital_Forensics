import React from 'react';

function StatCard({ title, value, subtitle }) {
  return (
    <section className="card stat-card">
      <p className="eyebrow">{title}</p>
      <h3>{value}</h3>
      <span>{subtitle}</span>
    </section>
  );
}

export default StatCard;
