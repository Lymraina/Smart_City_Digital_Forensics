import axios from 'axios';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  timeout: 120000,
});

export const fetchDashboard = async () => (await api.get('/dashboard')).data;
export const fetchAttacks = async () => (await api.get('/attacks')).data;
export const fetchPrivacy = async () => (await api.get('/privacy')).data;
export const fetchMetrics = async () => (await api.get('/metrics')).data;
export const fetchDevices = async () => (await api.get('/devices')).data;
export const triggerTraining = async () => (await api.post('/train')).data;

export default api;
