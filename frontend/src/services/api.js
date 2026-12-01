import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1",
  timeout: 600000,
  withCredentials: true,
});

export function getApiError(error) {
  if (error.response?.data?.detail) {
    return typeof error.response.data.detail === "string"
      ? error.response.data.detail
      : "The request could not be completed. Check your input and try again.";
  }
  if (error.code === "ECONNABORTED") return "The analysis is taking longer than expected. Please try again.";
  if (error.request) return "Could not reach the analysis service. Make sure the backend is running and try again.";
  return error.message || "Something went wrong. Please try again.";
}

export async function analyzeResume(file) {
  const formData = new FormData();
  formData.append("file", file);
  const { data } = await api.post("/resumes/analyze", formData);
  return data;
}

export async function fetchAnalysisHistory() {
  const { data } = await api.get("/resumes/history");
  return data;
}

export async function fetchSavedAnalysis(analysisId) {
  const { data } = await api.get(`/resumes/${analysisId}`);
  return data;
}

export async function fetchRecommendations() {
  const { data } = await api.get("/jobs/recommendations");
  return data;
}

export async function authenticate(credentials, mode) {
  const { data } = await api.post(`/auth/${mode}`, credentials);
  return data;
}

export async function fetchCurrentUser() {
  const { data } = await api.get("/auth/me");
  return data;
}

export async function logout() {
  await api.post("/auth/logout");
}

export default api;