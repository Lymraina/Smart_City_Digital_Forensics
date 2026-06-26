import React from 'react';

function AttackMonitoring({ attacks }) {
  return (
    <div className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">Security Events</p>
          <h2>Attack Monitoring</h2>
        </div>
      </div>

      <section className="card table-card">
        <table>
          <thead>
            <tr>
              <th>Attack Type</th>
              <th>Device ID</th>
              <th>Confidence Score</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody>
            {attacks.length > 0 ? (
              attacks.map((attack, index) => (
                <tr key={`${attack.device_id}-${attack.timestamp}-${index}`}>
                  <td>{attack.attack}</td>
                  <td>{attack.device_id}</td>
                  <td>{attack.confidence}</td>
                  <td>{attack.timestamp}</td>
                </tr>
              ))
            ) : (
              <tr>
                <td colSpan="4">No attack events available.</td>
              </tr>
            )}
          </tbody>
        </table>
      </section>
    </div>
  );
}

export default AttackMonitoring;
