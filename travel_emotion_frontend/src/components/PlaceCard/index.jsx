import React, { useState } from "react";
import useAppStore from "../../store/useAppStore";

export default function PlaceCard({ place, onGenerateImage, onReview }) {
  const generatedImages = useAppStore((s) => s.generatedImages);

  const placeKey = place?.name || place?.id || "unknown";
  const imageState = generatedImages[placeKey];
  const [lightbox, setLightbox] = useState(false);

  const name = place?.name || "Địa điểm";
  const category = place?.category || place?.loai_hinh || "Du lịch";

  return (
    <div style={{
      background: "rgba(17, 24, 39, 0.8)",
      border: "1px solid rgba(255, 255, 255, 0.1)",
      borderRadius: "20px",
      overflow: "hidden",
      marginBottom: "20px",
      color: "white",
      fontFamily: "sans-serif"
    }}>
      <div style={{ position: "relative", aspectRatio: "16/9", background: "#1f2937" }}>
        {imageState?.loading ? (
          <div style={{ position: "absolute", inset: 0, display: "flex", alignItems: "center", justifyContent: "center", background: "rgba(0,0,0,0.6)" }}>
            <div style={{ width: "24px", height: "24px", border: "3px solid #10b981", borderTopColor: "transparent", borderRadius: "50%", animation: "spin 1s linear infinite" }}></div>
            <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
          </div>
        ) : imageState?.url ? (
          <img
            src={imageState.url}
            alt={name}
            style={{ width: "100%", height: "100%", objectFit: "cover", cursor: "zoom-in" }}
            onClick={() => setLightbox(true)}
          />
        ) : (
          <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center" }}>
            <button
              onClick={() => onGenerateImage(place)}
              style={{ padding: "8px 16px", background: "#10b981", border: "none", borderRadius: "20px", color: "white", fontSize: "11px", cursor: "pointer", fontWeight: "bold" }}
            >
              ✨ Sinh ảnh AI
            </button>
          </div>
        )}
      </div>

      <div style={{ padding: "16px" }}>
        <div style={{ fontSize: "10px", color: "#10b981", fontWeight: "bold", marginBottom: "4px" }}>
          {category}
        </div>
        <h3 style={{ margin: "0 0 4px 0", fontSize: "18px" }}>{name}</h3>

        <div style={{ display: "flex", justifyContent: "space-between", paddingTop: "12px", borderTop: "1px solid rgba(255,255,255,0.1)" }}>
          <button onClick={() => onReview(place)} style={{ background: "none", border: "none", color: "#9ca3af", fontSize: "12px", cursor: "pointer" }}>
            💬 Đánh giá
          </button>
          {imageState?.url && (
            <button onClick={() => onGenerateImage(place)} style={{ background: "none", border: "none", color: "#10b981", fontSize: "12px", cursor: "pointer" }}>
              🔄 Vẽ lại
            </button>
          )}
        </div>
      </div>

      {lightbox && imageState?.url && (
        <div
          style={{ position: "fixed", inset: 0, background: "rgba(0,0,0,0.9)", zIndex: 9999, display: "flex", alignItems: "center", justifyContent: "center" }}
          onClick={() => setLightbox(false)}
        >
          <img src={imageState.url} style={{ maxWidth: "90%", maxHeight: "90%", borderRadius: "8px" }} alt="Full" />
        </div>
      )}
    </div>
  );
}
