import React from 'react';
import StatCard from '../components/StatCard';

function Dashboard({ dashboard, metrics }) {
  return (
    <div className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">Overview</p>
          <h2>Federated Cyberattack Detection Dashboard</h2>
        </div>
      </div>

      <div className="stats-grid">
        <StatCard title="Total Attacks" value={dashboard.total_attacks} subtitle="Detected malicious events" />
        <StatCard title="Active Devices" value={dashboard.active_devices} subtitle="Simulated IoT clients online" />
        <StatCard title="FL Round" value={dashboard.round} subtitle="Latest communication round" />
        <StatCard title="Global Accuracy" value={`${dashboard.accuracy}%`} subtitle="Aggregated test accuracy" />
      </div>

      <section className="card summary-card">
        <h3>Research Objective Snapshot</h3>
        <p>
          The system trains a shared intrusion-detection model using federated learning so each device keeps
          raw CICIoT2023 traffic local while only model weights are sent to the aggregation server.
        </p>
        <div className="metric-strip">
          <span>Precision: {metrics.precision}%</span>
          <span>Recall: {metrics.recall}%</span>
          <span>F1 Score: {metrics.f1_score}%</span>
        </div>
      </section>
    </div>
  );
}

export default Dashboard;
