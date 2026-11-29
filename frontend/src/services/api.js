import axios from "axios";

// Configured at build time. Falls back to the local FastAPI port so
// `npm run dev` keeps working without an .env file.
const configuredBaseUrl =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const baseURL = configuredBaseUrl.replace(/\/+$/, "");

const api = axios.create({
  baseURL,
});

export const checkApiHealth = async () => {
  const response = await api.get("/health", { timeout: 5000 });
  return response.data;
};

export const submitAnalysis = async (repoUrl) => {
  const response = await api.post("/api/analyze", {
    repo_url: repoUrl,
  });

  return response.data;
};

export const getAnalysisJob = async (jobId) => {
  const response = await api.get(
    `/api/analyze/${encodeURIComponent(jobId)}`
  );

  return response.data;
};

export default api;
