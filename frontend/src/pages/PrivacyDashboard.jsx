import React from 'react';

function PrivacyDashboard({ privacy }) {
  const rounds = privacy.length;

  return (
    <div className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">Privacy Controls</p>
          <h2>Privacy Dashboard</h2>
        </div>
      </div>

      <div className="stats-grid">
        <section className="card stat-card">
          <p className="eyebrow">Raw Data Shared</p>
          <h3>NO</h3>
          <span>Client traffic remains on-device</span>
        </section>
        <section className="card stat-card">
          <p className="eyebrow">Model Weights Shared</p>
          <h3>YES</h3>
          <span>FedAvg exchanges parameters only</span>
        </section>
        <section className="card stat-card">
          <p className="eyebrow">Communication Rounds</p>
          <h3>{rounds}</h3>
          <span>Privacy-preserving model updates</span>
        </section>
      </div>

      <section className="card table-card">
        <table>
          <thead>
            <tr>
              <th>Round</th>
              <th>Raw Data Shared</th>
              <th>Weights Shared</th>
            </tr>
          </thead>
          <tbody>
            {privacy.map((entry) => (
              <tr key={entry.round}>
                <td>{entry.round}</td>
                <td>{entry.raw_data_shared ? 'YES' : 'NO'}</td>
                <td>{entry.weights_shared ? 'YES' : 'NO'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </div>
  );
}

export default PrivacyDashboard;
