
import axios from "axios";

const api = axios.create({
  baseURL: "http://127.0.0.1:8000",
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
