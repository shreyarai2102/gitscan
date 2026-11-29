import axios from "axios";

// Configured at build time. Falls back to the local FastAPI port so
// `npm run dev` keeps working without an .env file.
const configuredBaseUrl =
  import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

const baseURL = configuredBaseUrl.replace(/\/+$/, "");

const api = axios.create({
  baseURL,
});

export const analyzeRepository = async (repoUrl) => {
  const response = await api.get("/api/analyze", {
    params: {
      repo_url: repoUrl,
    },
  });

  return response.data;
};

export default api;
