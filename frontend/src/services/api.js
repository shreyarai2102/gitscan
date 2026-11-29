import axios from "axios";

// Configured at build time. Falls back to the local FastAPI port so
// `npm run dev` keeps working without an .env file.
const configuredBaseUrl =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const baseURL = configuredBaseUrl.replace(/\/+$/, "");

const api = axios.create({
  baseURL,
});

// A free Render service can take about a minute to wake after 15 idle minutes,
// so callers may pass a longer timeout for the initial health check.
export const checkApiHealth = async (timeout = 5000) => {
  const response = await api.get("/health", { timeout });
  return response.data;
};

export const submitAnalysis = async (repoUrl) => {
  const response = await api.post(
    "/api/analyze",
    { repo_url: repoUrl },
    { timeout: 90000 }
  );

  return response.data;
};

export const getAnalysisJob = async (jobId) => {
  const response = await api.get(
    `/api/analyze/${encodeURIComponent(jobId)}`,
    { timeout: 65000 }
  );

  return response.data;
};

export default api;
