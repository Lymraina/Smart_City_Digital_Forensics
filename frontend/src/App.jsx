import React, { useEffect, useState } from 'react';
import { Navigate, Route, Routes } from 'react-router-dom';
import Layout from './components/Layout';
import AttackMonitoring from './pages/AttackMonitoring';
import Dashboard from './pages/Dashboard';
import DeviceView from './pages/DeviceView';
import ModelMetrics from './pages/ModelMetrics';
import PrivacyDashboard from './pages/PrivacyDashboard';
import {
  fetchAttacks,
  fetchDashboard,
  fetchDevices,
  fetchMetrics,
  fetchPrivacy,
  triggerTraining,
} from './services/api';

const emptyDashboard = {
  total_attacks: 0,
  active_devices: 4,
  accuracy: 0,
  round: 0,
};

const emptyMetrics = {
  accuracy: 0,
  precision: 0,
  recall: 0,
  f1_score: 0,
  confusion_matrix: [],
  accuracy_history: [],
  loss_history: [],
  round_history: [],
  precision_history: [],
  recall_history: [],
  f1_history: [],
  class_names: [],
};

function App() {
  const [dashboard, setDashboard] = useState(emptyDashboard);
  const [attacks, setAttacks] = useState([]);
  const [privacy, setPrivacy] = useState([]);
  const [metrics, setMetrics] = useState(emptyMetrics);
  const [devices, setDevices] = useState([]);
  const [loading, setLoading] = useState(true);
  const [training, setTraining] = useState(false);
  const [error, setError] = useState('');

  const loadData = async () => {
    setLoading(true);
    setError('');
    try {
      const [dashboardData, attacksData, privacyData, metricsData, devicesData] = await Promise.all([
        fetchDashboard(),
        fetchAttacks(),
        fetchPrivacy(),
        fetchMetrics(),
        fetchDevices(),
      ]);

      setDashboard(dashboardData);
      setAttacks(attacksData);
      setPrivacy(privacyData);
      setMetrics(metricsData);
      setDevices(devicesData);
    } catch (loadError) {
      setError('Unable to connect to the backend API. Start FastAPI on port 8000 and retry.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleTraining = async () => {
    setTraining(true);
    setError('');
    try {
      const response = await triggerTraining();
      setDashboard(response.dashboard);
      setAttacks(response.attacks);
      setPrivacy(response.privacy);
      setMetrics(response.metrics);
      setDevices(response.device_status);
    } catch (trainError) {
      setError('Training request failed. Check the backend logs and dataset configuration.');
    } finally {
      setTraining(false);
    }
  };

  return (
    <Layout onTrain={handleTraining} training={training}>
      <div className="startup-banner">
        <strong>Frontend status:</strong> React mounted successfully.
      </div>
      {error ? <div className="alert error">{error}</div> : null}
      {loading ? (
        <div className="card loading-card">Loading dashboard data...</div>
      ) : (
        <Routes>
          <Route path="/" element={<Dashboard dashboard={dashboard} metrics={metrics} />} />
          <Route path="/attacks" element={<AttackMonitoring attacks={attacks} />} />
          <Route path="/privacy" element={<PrivacyDashboard privacy={privacy} />} />
          <Route path="/metrics" element={<ModelMetrics metrics={metrics} />} />
          <Route path="/devices" element={<DeviceView devices={devices} />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      )}
    </Layout>
  );
}

export default App;
