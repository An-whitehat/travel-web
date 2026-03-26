/**
 * src/store/useAppStore.js
 * ─────────────────────────
 * Zustand store — global state cho toàn ứng dụng.
 */
import { create } from "zustand";

const useAppStore = create((set, get) => ({
  // ── Emotions ────────────────────────────────────────────────────────────────
  emotions:        [],
  selectedEmotion: null,
  setEmotions:     (emotions)        => set({ emotions }),
  setSelectedEmotion: (emotion) => {
    set({ selectedEmotion: emotion, places: [], generatedImages: {} });
    // Cập nhật CSS variable cho theme màu động
    if (emotion?.color) {
      document.documentElement.style.setProperty("--emotion-color", emotion.color);
      document.documentElement.style.setProperty("--emotion-glow",  emotion.color + "30");
    }
  },

  // ── Places ──────────────────────────────────────────────────────────────────
  places:      [],
  totalPlaces: 0,
  setPlaces:   (places, total) => set({ places, totalPlaces: total }),

  // ── Selected Place (for detail modal) ────────────────────────────────────
  selectedPlace:    null,
  setSelectedPlace: (place) => set({ selectedPlace: place }),

  // ── Generated Images cache: { [place_id]: { url, loading, error } } ───────
  generatedImages: {},
  setImageLoading: (placeId) =>
    set((s) => ({
      generatedImages: {
        ...s.generatedImages,
        [placeId]: { url: null, loading: true, error: null },
      },
    })),
  setImageSuccess: (placeId, url) =>
    set((s) => ({
      generatedImages: {
        ...s.generatedImages,
        [placeId]: { url, loading: false, error: null },
      },
    })),
  setImageError: (placeId, error) =>
    set((s) => ({
      generatedImages: {
        ...s.generatedImages,
        [placeId]: { url: null, loading: false, error },
      },
    })),

  // ── Loading states ──────────────────────────────────────────────────────────
  loadingEmotions: false,
  loadingPlaces:   false,
  setLoadingEmotions: (v) => set({ loadingEmotions: v }),
  setLoadingPlaces:   (v) => set({ loadingPlaces: v }),

  // ── Search query ────────────────────────────────────────────────────────────
  searchQuery: "",
  setSearchQuery: (q) => set({ searchQuery: q }),

  // ── Active image style ──────────────────────────────────────────────────────
  imageStyle: "photorealistic",
  setImageStyle: (s) => set({ imageStyle: s }),
}));

export default useAppStore;
