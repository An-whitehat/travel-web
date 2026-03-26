/**
 * src/api/services.js
 * ────────────────────
 * Centralized API calls. Tự động chuyển sang Mock khi REACT_APP_MOCK_API=true.
 * Frontend chỉ import từ file này, không gọi axios trực tiếp.
 */
import api from "./axiosInstance";
import { mockHandler } from "./mockData";

const IS_MOCK = process.env.REACT_APP_MOCK_API === "true";

// ── Emotions ─────────────────────────────────────────────────────────────────
export const emotionsService = {
  getAll: () =>
    IS_MOCK ? mockHandler.getEmotions() : api.get("/emotions/"),
};

// ── Places ───────────────────────────────────────────────────────────────────
export const placesService = {
  getByEmotion: (emotion, params = {}) =>
    IS_MOCK
      ? mockHandler.getPlacesByEmotion(emotion, params)
      : api.get("/places/", { params: { emotion, ...params } }),

  getById: (id) =>
    IS_MOCK ? mockHandler.getPlaceDetail(id) : api.get(`/places/${id}/`),

  search: (q, limit = 10) =>
    IS_MOCK ? mockHandler.searchPlaces(q) : api.get("/places/search/", { params: { q, limit } }),

  getCategories: () =>
    IS_MOCK
      ? Promise.resolve({ data: { data: ["Beach", "Mountain", "Culture", "Heritage", "Nature", "City"] } })
      : api.get("/places/categories/"),

  getTopRated: (limit = 6) =>
    IS_MOCK
      ? Promise.resolve({ data: { data: [] } })
      : api.get("/places/top/", { params: { limit } }),
};

// ── Images ───────────────────────────────────────────────────────────────────
export const imagesService = {
  generate: ({ place_name, emotion, category = "", style = "photorealistic", place_id }) =>
    IS_MOCK
      ? mockHandler.generateImage(place_name, emotion)
      : api.post("/images/generate/", { place_name, emotion, category, style, place_id }),

  getProviders: () =>
    IS_MOCK
      ? Promise.resolve({ data: { active_provider: "mock", available_providers: [] } })
      : api.get("/images/providers/"),
};

// ── Auth ─────────────────────────────────────────────────────────────────────
export const authService = {
  register: (data)  => api.post("/auth/register/", data),
  login:    (data)  => api.post("/auth/login/", data),
  logout:   (data)  => api.post("/auth/logout/", data),
  getMe:    ()      => api.get("/auth/me/"),
  refresh:  (token) => api.post("/auth/token/refresh/", { refresh: token }),
};

// ── Health ───────────────────────────────────────────────────────────────────
export const healthService = {
  check: () =>
    IS_MOCK
      ? Promise.resolve({ data: { status: "ok (mock)", services: { django: true, neo4j: true } } })
      : api.get("/health/"),
};
// ── Reviews ──────────────────────────────────────────────────────────────────
export const reviewsService = {
    submitReview: (data) =>
        api.post("/reviews/submit/", data),
    getReviews: (ten) =>
        api.get("/reviews/", { params: { ten } }),
};