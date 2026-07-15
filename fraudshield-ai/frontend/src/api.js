import axios from "axios";

// Backend FastAPI server ka base URL. Agar backend kisi aur port/host pe
// chal raha ho, to sirf yaha change karna hoga.
const BASE_URL = "http://localhost:8000/api/v1";

export const api = axios.create({ baseURL: BASE_URL });

export const submitTransaction = (payload) =>
  api.post("/transactions", payload).then((r) => r.data);

export const getAlerts = (riskLevel) =>
  api.get("/alerts", { params: riskLevel ? { risk_level: riskLevel } : {} }).then((r) => r.data);

export const getDashboardStats = () =>
  api.get("/dashboard/stats").then((r) => r.data);

export const getCustomerRisk = (customerId) =>
  api.get(`/customer/${customerId}`).then((r) => r.data);

export const updateCase = (transactionId, payload) =>
  api.post(`/cases/${transactionId}`, payload).then((r) => r.data);

export const getModelMetrics = () =>
  api.get("/model/metrics").then((r) => r.data);