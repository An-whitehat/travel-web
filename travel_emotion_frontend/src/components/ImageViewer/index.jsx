/**
 * src/components/ImageViewer/index.jsx
 * ────────────────────────────────────────
 * Hiển thị ảnh AI được sinh ra với hiệu ứng mượt mà.
 * States: idle → loading (shimmer) → loaded (fade-in) → error
 */
import { useState } from "react";
import { ImageSkeleton } from "../Skeleton";
import { ErrorMessage } from "../ErrorBoundary";

const IMAGE_STYLES = [
  { key: "photorealistic",  label: "Thực tế",    icon: "📸" },
  { key: "cinematic",       label: "Điện ảnh",   icon: "🎬" },
  { key: "watercolor",      label: "Màu nước",   icon: "🎨" },
  { key: "oil painting",    label: "Sơn dầu",    icon: "🖼️" },
  { key: "dreamy",          label: "Mơ mộng",    icon: "✨" },
];

// ── Single image card ─────────────────────────────────────────────────────────
export function GeneratedImageCard({ imageState, place, emotion, onGenerate, style, onStyleChange }) {
  const [imgLoaded, setImgLoaded] = useState(false);
  const { url, loading, error } = imageState || {};

  return (
    <div className="space-y-3">
      {/* Image display area */}
      <div className="relative rounded-2xl overflow-hidden"
        style={{ aspectRatio: "16/9", background: "var(--ink-muted)" }}>

        {/* Loading state */}
        {loading && (
          <div className="absolute inset-0 flex flex-col items-center justify-center gap-4">
            <div className="skeleton absolute inset-0" />
            <div className="relative z-10 flex flex-col items-center gap-3">
              <div className="w-10 h-10 rounded-full border-2 border-t-transparent animate-spin"
                style={{ borderColor: emotion?.color, borderTopColor: "transparent" }} />
              <p className="text-frost-dim text-sm">DALL-E đang tạo ảnh...</p>
              <p className="text-frost-dim/50 text-xs">Khoảng 15-30 giây</p>
            </div>
          </div>
        )}

        {/* Error state */}
        {error && !loading && (
          <div className="absolute inset-0 flex items-center justify-center">
            <ErrorMessage
              message={error}
              onRetry={() => onGenerate(place)}
            />
          </div>
        )}

        {/* Success state */}
        {url && (
          <>
            {!imgLoaded && <div className="skeleton absolute inset-0" />}
            <img
              src={url}
              alt={`AI ảnh ${place.name}`}
              onLoad={() => setImgLoaded(true)}
              className={`w-full h-full object-cover transition-opacity duration-700 ${imgLoaded ? "opacity-100" : "opacity-0"}`}
            />
            {/* Overlay gradient */}
            <div className="absolute inset-0 bg-gradient-to-t from-ink/60 via-transparent to-transparent pointer-events-none" />
            {/* Caption */}
            <div className="absolute bottom-0 left-0 right-0 p-4">
              <p className="text-white text-sm font-medium">{place.name}</p>
              <p className="text-frost-muted text-xs mt-0.5">{place.city}, {place.country}</p>
            </div>
          </>
        )}

        {/* Idle state — generate button */}
        {!url && !loading && !error && (
          <div className="absolute inset-0 flex flex-col items-center justify-center gap-4">
            <div className="text-center">
              <span className="text-5xl opacity-20 block mb-3">🖼️</span>
              <p className="text-frost-dim text-sm">Chưa có ảnh AI</p>
            </div>
            <button
              onClick={() => onGenerate(place)}
              className="px-6 py-3 rounded-full font-semibold text-sm transition-all hover:scale-105 active:scale-95"
              style={{ background: emotion?.color, color: "#0A0B0F" }}>
              ✨ Tạo ảnh với AI
            </button>
          </div>
        )}
      </div>

      {/* Style picker (only show when idle or after generated) */}
      {!loading && (
        <div className="flex gap-2 flex-wrap">
          {IMAGE_STYLES.map((s) => (
            <button
              key={s.key}
              onClick={() => onStyleChange(s.key)}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs font-medium transition-all"
              style={{
                background: style === s.key ? emotion?.color + "30" : "rgba(255,255,255,0.05)",
                color:      style === s.key ? emotion?.color : "rgba(255,255,255,0.5)",
                border:     `1px solid ${style === s.key ? emotion?.color + "50" : "rgba(255,255,255,0.08)"}`,
              }}>
              {s.icon} {s.label}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}

// ── Full-screen lightbox ───────────────────────────────────────────────────────
export function ImageLightbox({ url, placeName, onClose }) {
  return (
    <div className="fixed inset-0 z-[100] flex items-center justify-center p-4 animate-fade-in"
      onClick={onClose}
      style={{ background: "rgba(0,0,0,0.9)" }}>
      <button
        className="absolute top-4 right-4 w-10 h-10 flex items-center justify-center rounded-full glass text-white hover:bg-white/10 transition-colors"
        onClick={onClose}>
        ✕
      </button>
      <img
        src={url}
        alt={placeName}
        className="max-w-full max-h-[90vh] rounded-2xl object-contain shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      />
    </div>
  );
}
