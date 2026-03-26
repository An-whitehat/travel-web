/**
 * src/pages/Home/index.jsx
 */
import { useEffect, useRef, useState } from "react";
import toast from "react-hot-toast";
import EmotionInput from "../../components/EmotionInput";
import PlaceCard from "../../components/PlaceCard";
import { PlaceCardSkeleton } from "../../components/Skeleton";
import { ErrorMessage, EmptyState } from "../../components/ErrorBoundary";
import useAppStore from "../../store/useAppStore";
import ReviewModal from "../../components/ReviewModal/ReviewModal";
import { emotionsService, placesService, imagesService } from "../../api/services";

export default function HomePage() {
  const {
    emotions, setEmotions, loadingEmotions, setLoadingEmotions,
    selectedEmotion, setSelectedEmotion,
    places, setPlaces, loadingPlaces, setLoadingPlaces,
    setImageLoading, setImageSuccess, setImageError, imageStyle,
  } = useAppStore();

  const resultsRef = useRef(null);
  const [reviewItem, setReviewItem] = useState(null);

  useEffect(() => {
    if (emotions.length > 0) return;
    const load = async () => {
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
    load();
  }, [emotions.length, setEmotions, setLoadingEmotions]);

  const handleEmotionSelect = async (emotion) => {
    setSelectedEmotion(emotion);
    setLoadingPlaces(true);
    try {
      const res = await placesService.getByEmotion(emotion.name || emotion.id, { limit: 9 });
      const list = res.data.data || [];
      setPlaces(list, res.data.total || list.length);
      if (list.length === 0) {
        toast("Không tìm thấy địa điểm phù hợp.", { icon: "🗺️" });
      }
      setTimeout(() => resultsRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 200);
    } catch (err) {
      toast.error(err?.message || "Không thể tải địa điểm.");
      setPlaces([], 0);
    } finally {
      setLoadingPlaces(false);
    }
  };

  const handleGenerateImage = async (place) => {
    const placeId = place.name || place.id || Math.random().toString();
    setImageLoading(placeId);
    try {
      const res = await imagesService.generate({
        place_name: place.name,
        emotion:    selectedEmotion?.name || "peaceful",
        category:   place.category || "",
        style:      imageStyle,
        place_id:   placeId,
      });

      // Logic quan trọng: Xử lý cả URL và Base64 để hiển thị ảnh
      const displayUrl = res.data.image_b64 
        ? `data:image/png;base64,${res.data.image_b64}` 
        : res.data.image_url;

      if (displayUrl) {
        setImageSuccess(placeId, displayUrl);
        toast.success("Ảnh đã được tạo!", { icon: "🎨", duration: 2000 });
      } else {
        throw new Error(res.data.error || "Không nhận được dữ liệu ảnh.");
      }
    } catch (err) {
      setImageError(placeId, err?.message || "Lỗi sinh ảnh.");
      toast.error(err?.message || "Lỗi sinh ảnh.");
    }
  };

  return (
    <div className="min-h-screen pt-20">
      <div className="fixed inset-0 pointer-events-none"
        style={{
          background: selectedEmotion
            ? `radial-gradient(ellipse 70% 50% at 50% 0%, ${selectedEmotion.color}10, transparent 70%)`
            : "radial-gradient(ellipse 70% 50% at 50% 0%, #6EE7B710, transparent 70%)",
          transition: "background 1s ease",
        }}
      />

      <section className="relative z-10 text-center px-6 py-16 md:py-24 max-w-5xl mx-auto">
        <p className="text-frost-dim text-xs tracking-[0.4em] uppercase mb-8 animate-fade-up">
          Cảm xúc dẫn đường · AI vẽ tương lai
        </p>
        <h1 className="font-display text-5xl md:text-7xl lg:text-8xl font-bold text-white mb-6 leading-[0.95] animate-fade-up">
          Bạn đang
          <br />
          <em className="italic transition-colors duration-700"
            style={{ color: selectedEmotion?.color || "#6EE7B7" }}>
            {selectedEmotion?.label || "cảm thấy như thế nào?"}
          </em>
        </h1>
        <p className="text-frost-muted text-lg max-w-xl mx-auto mb-12 leading-relaxed animate-fade-up">
          Chọn cảm xúc của bạn — AI sẽ gợi ý địa điểm hoàn hảo và <span style={{ color: selectedEmotion?.color || "#6EE7B7" }}>sinh ảnh độc quyền</span> từ Neo4j Graph
        </p>
        <div className="animate-fade-up">
          <EmotionInput
            emotions={emotions}
            loading={loadingEmotions}
            onSelect={handleEmotionSelect}
          />
        </div>
      </section>

      <section ref={resultsRef} className="relative z-10 px-6 pb-24 max-w-7xl mx-auto">
        {loadingPlaces ? (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
            {Array.from({ length: 6 }).map((_, i) => <PlaceCardSkeleton key={i} />)}
          </div>
        ) : places.length > 0 ? (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-6">
            {places.map((place) => (
              <PlaceCard
                key={place.name || place.id}
                place={place}
                onGenerateImage={handleGenerateImage}
                onReview={setReviewItem}
              />
            ))}
          </div>
        ) : selectedEmotion ? (
          <EmptyState icon="🗺️" title="Không tìm thấy địa điểm" />
        ) : (
          <EmptyState icon="👆" title="Chọn một cảm xúc để bắt đầu" />
        )}
      </section>
      <ReviewModal item={reviewItem} onClose={() => setReviewItem(null)} />
    </div>
  );
}
