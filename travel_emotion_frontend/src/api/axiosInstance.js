/**
 * src/api/axiosInstance.js
 * ─────────────────────────
 * Axios singleton với:
 *  - Request interceptor: gắn JWT token tự động
 *  - Response interceptor: normalize lỗi thành toast-friendly messages
 *  - Mock API mode: hoạt động offline khi REACT_APP_MOCK_API=true
 */
import axios from "axios";
import toast from "react-hot-toast";

// ── Config ──────────────────────────────────────────────────────────────────
const IS_MOCK    = process.env.REACT_APP_MOCK_API === "true";
const BASE_URL   = process.env.REACT_APP_API_URL || "http://localhost:8000/api/v1";
const TIMEOUT_MS = 30_000;

// ── Tạo instance ────────────────────────────────────────────────────────────
const api = axios.create({
  baseURL: BASE_URL,
  timeout: TIMEOUT_MS,
  headers: { "Content-Type": "application/json" },
});

// ── Request Interceptor ─────────────────────────────────────────────────────
api.interceptors.request.use(
  (config) => {
    // Gắn JWT access token nếu có
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    // Mock mode: log để debug
    if (IS_MOCK) {
      console.info("[MockAPI] →", config.method?.toUpperCase(), config.url, config.params || config.data);
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// ── Response Interceptor ────────────────────────────────────────────────────
api.interceptors.response.use(
  (response) => response,
  async (error) => {
    const { response, config } = error;
    const status  = response?.status;
    const message = response?.data?.error?.message
                 || response?.data?.error
                 || response?.data?.detail
                 || "Đã xảy ra lỗi, vui lòng thử lại.";

    // 401 → tự động refresh token
    if (status === 401 && !config._retry) {
      config._retry = true;
      try {
        const refreshToken = localStorage.getItem("refresh_token");
        const { data } = await axios.post(`${BASE_URL}/auth/token/refresh/`, {
          refresh: refreshToken,
        });
        localStorage.setItem("access_token", data.access);
        config.headers.Authorization = `Bearer ${data.access}`;
        return api(config);
      } catch {
        localStorage.removeItem("access_token");
        localStorage.removeItem("refresh_token");
        toast.error("Phiên đăng nhập hết hạn. Vui lòng đăng nhập lại.");
      }
    }

    // 503 → image gen service down
    if (status === 503) {
      toast.error("Dịch vụ sinh ảnh tạm thời không khả dụng.");
    }

    // 500 → server error
    if (status === 500) {
      toast.error("Lỗi máy chủ nội bộ. Vui lòng thử lại sau.");
    }

    return Promise.reject({
      status,
      message,
      raw: error,
    });
  }
);

export default api;
