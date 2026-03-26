/**
 * src/components/Layout/Navbar.jsx
 */
import { Link, useLocation } from "react-router-dom";
import useAppStore from "../../store/useAppStore";
export default function Navbar() {
  const { pathname } = useLocation();
  const { selectedEmotion } = useAppStore();
  const isMock = process.env.REACT_APP_MOCK_API === "true";
  return (
    <nav className="fixed top-0 left-0 right-0 z-50 px-6 md:px-10 py-4"
      style={{ background: "rgba(10,11,15,0.85)", backdropFilter: "blur(20px)", borderBottom: "1px solid rgba(255,255,255,0.06)" }}>
      <div className="max-w-7xl mx-auto flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3 group">
          <span className="text-2xl group-hover:animate-float transition-all">✈️</span>
          <div>
            <span className="font-display text-xl font-bold text-white tracking-tight">
              Travel<span style={{ color: "var(--emotion-color)", transition: "color 0.6s" }}>Emotion</span>
            </span>
          </div>
        </Link>
        {selectedEmotion && (
          <div className="hidden md:flex items-center gap-2 px-4 py-2 rounded-full glass"
            style={{ borderColor: selectedEmotion.color + "40" }}>
            <span className="text-lg">{selectedEmotion.emoji}</span>
            <span className="text-sm font-medium" style={{ color: selectedEmotion.color }}>
              {selectedEmotion.label}
            </span>
          </div>
        )}
        <div className="flex items-center gap-4">
          <Link to="/"
            className={`text-sm font-medium transition-colors ${
              pathname === "/" ? "text-white" : "text-frost-dim hover:text-white"
            }`}>
            Trang chu
          </Link>
        </div>
      </div>
    </nav>
  );
}