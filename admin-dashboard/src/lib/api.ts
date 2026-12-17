import axios from "axios";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000/api/v1";

export const api = axios.create({
  baseURL: API_BASE_URL,
  headers: { "Content-Type": "application/json" },
});

api.interceptors.request.use((config) => {
  const token = localStorage.getItem("careerhub_access_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const original = error.config;
    if (error.response?.status === 401 && !original._retry) {
      original._retry = true;
      const refresh = localStorage.getItem("careerhub_refresh_token");
      if (refresh) {
        try {
          const res = await axios.post(`${API_BASE_URL}/auth/token/refresh/`, {
            refresh,
          });
          localStorage.setItem("careerhub_access_token", res.data.access);
          if (res.data.refresh) {
            localStorage.setItem("careerhub_refresh_token", res.data.refresh);
          }
          original.headers.Authorization = `Bearer ${res.data.access}`;
          return api(original);
        } catch {
          localStorage.removeItem("careerhub_access_token");
          localStorage.removeItem("careerhub_refresh_token");
          localStorage.removeItem("careerhub_user");
          window.location.href = "/login";
        }
      }
    }
    return Promise.reject(error);
  }
);

export function formatINR(amount?: number | null): string {
  if (!amount) return "Not disclosed";
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0,
  }).format(amount);
}
