import React from 'react';
import DeviceCard from '../components/DeviceCard';

function DeviceView({ devices }) {
  return (
    <div className="page">
      <div className="page-header">
        <div>
          <p className="eyebrow">Simulated Clients</p>
          <h2>Device View</h2>
        </div>
      </div>

      <div className="device-grid">
        {devices.map((device) => (
          <DeviceCard key={device.deviceId} device={device} />
        ))}
      </div>
    </div>
  );
}

export default DeviceView;
