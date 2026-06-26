import React from 'react';

function DeviceCard({ device }) {
  return (
    <article className="card device-card">
      <div className="device-header">
        <h3>{device.name}</h3>
        <span className="status-chip">{device.status}</span>
      </div>
      <p><strong>Device ID:</strong> {device.deviceId}</p>
      <p><strong>Local Samples:</strong> {device.samples}</p>
      <p><strong>Data Sharing:</strong> Raw data stays local</p>
      <p><strong>Federated Exchange:</strong> Model weights only</p>
    </article>
  );
}

export default DeviceCard;
