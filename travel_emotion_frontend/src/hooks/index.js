/**
 * src/hooks/useEmotions.js — fetch emotions on mount
 */
import { useEffect } from "react";
import { emotionsService } from "../api/services";
import useAppStore from "../store/useAppStore";
import toast from "react-hot-toast";

export function useEmotions() {
  const { emotions, setEmotions, loadingEmotions, setLoadingEmotions } = useAppStore();

  useEffect(() => {
    if (emotions.length > 0) return; // already loaded

    const fetch = async () => {
      setLoadingEmotions(true);
      try {
        const res = await emotionsService.getAll();
        setEmotions(res.data.data || []);
      } catch (err) {
        toast.error(err?.message || "Không thể tải danh sách cảm xúc.");
      } finally {
        setLoadingEmotions(false);
      }
    };

    fetch();
  }, []); // eslint-disable-line

  return { emotions, loading: loadingEmotions };
}

/**
 * src/hooks/usePlaces.js — fetch places when emotion changes
 */
export function usePlaces() {
  const {
    selectedEmotion, places, setPlaces, loadingPlaces, setLoadingPlaces,
  } = useAppStore();
  const { placesService } = require("../api/services");

  const fetchPlaces = async (emotion, params = {}) => {
    setLoadingPlaces(true);
    try {
      const res = await placesService.getByEmotion(emotion.name || emotion.id, params);
      setPlaces(res.data.data || [], res.data.total || 0);
    } catch (err) {
      toast.error(err?.message || "Không thể tải địa điểm.");
      setPlaces([], 0);
    } finally {
      setLoadingPlaces(false);
    }
  };

  return { places, loading: loadingPlaces, fetchPlaces };
}

/**
 * src/hooks/useGenerateImage.js — generate AI image for a place
 */
export function useGenerateImage() {
  const { selectedEmotion, imageStyle, generatedImages, setImageLoading, setImageSuccess, setImageError } = useAppStore();
  const { imagesService } = require("../api/services");

  const generate = async (place) => {
    const placeId = place.id;
    if (generatedImages[placeId]?.url || generatedImages[placeId]?.loading) return;

    setImageLoading(placeId);
    try {
      const res = await imagesService.generate({
        place_name: place.name,
        emotion:    selectedEmotion?.name || "peaceful",
        category:   place.category || "",
        style:      imageStyle,
        place_id:   placeId,
      });
      setImageSuccess(placeId, res.data.image_url);
    } catch (err) {
      setImageError(placeId, err?.message || "Lỗi sinh ảnh.");
      toast.error("Không thể tạo ảnh cho địa điểm này. Thử lại sau.");
    }
  };

  return { generate, generatedImages };
}
