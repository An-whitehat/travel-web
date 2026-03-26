/**
 * src/components/EmotionInput/index.jsx
 * ────────────────────────────────────────
 * Người dùng có thể:
 *  1. Nhập cảm xúc bằng văn bản (text input với autocomplete)
 *  2. Chọn biểu tượng cảm xúc từ grid
 */
import { useState, useRef, useEffect } from "react";
import useAppStore from "../../store/useAppStore";
import { EmotionCardSkeleton } from "../Skeleton";

export default function EmotionInput({ emotions, loading, onSelect }) {
  const { selectedEmotion } = useAppStore();
  const [text, setText] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const inputRef = useRef(null);

  // Text autocomplete
  useEffect(() => {
    if (!text.trim() || !emotions.length) {
      setSuggestions([]);
      return;
    }
    const q = text.toLowerCase();
    const matches = emotions.filter(
      (e) =>
        e.label?.toLowerCase().includes(q) ||
        e.name?.toLowerCase().includes(q) ||
        e.label_en?.toLowerCase().includes(q) ||
        (e.emoji && e.emoji.includes(q))
    );
    setSuggestions(matches);
  }, [text, emotions]);

  const handleTextSelect = (emotion) => {
    setText(emotion.label || emotion.name);
    setSuggestions([]);
    setShowSuggestions(false);
    onSelect(emotion);
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (suggestions.length > 0) handleTextSelect(suggestions[0]);
  };

  return (
    <div className="space-y-10">

      {/* ── Text Input ── */}
      <div className="relative max-w-xl mx-auto">
        <form onSubmit={handleSubmit}>
          <div className="relative">
            {/* Glow ring */}
            <div
              className="absolute inset-0 rounded-2xl blur-md opacity-30 pointer-events-none transition-all duration-500"
              style={{ background: `radial-gradient(circle, var(--emotion-color), transparent)` }}
            />

            {/* Input */}
            <div className="relative glass rounded-2xl flex items-center gap-3 px-5 py-4 transition-all duration-300"
              style={{ borderColor: selectedEmotion ? selectedEmotion.color + "50" : "rgba(255,255,255,0.1)" }}>
              <span className="text-2xl shrink-0">
                {selectedEmotion?.emoji || "💭"}
              </span>
              <input
                ref={inputRef}
                type="text"
                value={text}
                onChange={(e) => { setText(e.target.value); setShowSuggestions(true); }}
                onFocus={() => setShowSuggestions(true)}
                onBlur={() => setTimeout(() => setShowSuggestions(false), 200)}
                placeholder="Nhập cảm xúc... (bình yên, phiêu lưu, lãng mạn...)"
                className="flex-1 bg-transparent outline-none text-white placeholder-frost-dim text-base font-body"
              />
              {text && (
                <button type="button" onClick={() => { setText(""); setSuggestions([]); }}
                  className="text-frost-dim hover:text-white transition-colors text-lg">
                  ×
                </button>
              )}
              <button type="submit"
                className="shrink-0 px-4 py-2 rounded-xl text-sm font-semibold transition-all hover:scale-105 active:scale-95"
                style={{ background: "var(--emotion-color)", color: "#0A0B0F" }}>
                Tìm →
              </button>
            </div>

            {/* Autocomplete dropdown */}
            {showSuggestions && suggestions.length > 0 && (
              <div className="absolute top-full left-0 right-0 mt-2 glass rounded-xl overflow-hidden z-50 border border-white/10">
                {suggestions.map((e) => (
                  <button key={e.id}
                    onMouseDown={() => handleTextSelect(e)}
                    className="w-full flex items-center gap-3 px-4 py-3 hover:bg-white/5 transition-colors text-left">
                    <span className="text-xl">{e.emoji}</span>
                    <div>
                      <p className="text-white text-sm font-medium">{e.label || e.name}</p>
                      <p className="text-frost-dim text-xs">{e.label_en || e.name}</p>
                    </div>
                    <span className="ml-auto text-xs text-frost-dim">{e.place_count} địa điểm</span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </form>
      </div>

      {/* ── Emoji Grid Picker ── */}
      <div>
        <p className="text-center text-frost-dim text-xs tracking-[0.25em] uppercase mb-6">
          Hoặc chọn cảm xúc
        </p>

        {loading ? (
          <div className="grid grid-cols-3 sm:grid-cols-6 gap-3 max-w-2xl mx-auto">
            {Array.from({ length: 6 }).map((_, i) => (
              <EmotionCardSkeleton key={i} />
            ))}
          </div>
        ) : (
          <div className="grid grid-cols-3 sm:grid-cols-6 gap-3 max-w-2xl mx-auto">
            {emotions.map((emotion, i) => {
              const isSelected = selectedEmotion?.id === emotion.id || selectedEmotion?.name === emotion.name;
              return (
                <button
                  key={emotion.id || emotion.name}
                  onClick={() => { onSelect(emotion); setText(emotion.label || emotion.name); }}
                  className={`relative group rounded-2xl p-4 flex flex-col items-center gap-2 transition-all duration-300 anim-init animated stagger-${Math.min(i + 1, 6)}`}
                  style={{
                    background:   isSelected ? emotion.color + "20" : "rgba(255,255,255,0.04)",
                    border:       `1px solid ${isSelected ? emotion.color + "60" : "rgba(255,255,255,0.08)"}`,
                    transform:    isSelected ? "scale(1.05)" : "scale(1)",
                    boxShadow:    isSelected ? `0 0 30px ${emotion.color}30` : "none",
                  }}
                >
                  {/* Animated emoji */}
                  <span className={`text-3xl transition-transform duration-300 ${isSelected ? "animate-float" : "group-hover:scale-110"}`}>
                    {emotion.emoji}
                  </span>

                  {/* Label */}
                  <span className="text-xs font-medium text-center leading-tight"
                    style={{ color: isSelected ? emotion.color : "rgba(255,255,255,0.7)", fontFamily: "'Outfit', sans-serif" }}>
                    {emotion.label || emotion.name}
                  </span>

                  {/* Selected indicator */}
                  {isSelected && (
                    <div className="absolute top-2 right-2 w-2 h-2 rounded-full"
                      style={{ background: emotion.color }} />
                  )}
                </button>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
}
