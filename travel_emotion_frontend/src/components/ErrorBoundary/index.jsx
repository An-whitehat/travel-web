/**
 * src/components/ErrorBoundary/index.jsx
 * Class-based error boundary + functional ErrorMessage component.
 */
import { Component } from "react";

// ── ErrorMessage (inline error display) ──────────────────────────────────────
export function ErrorMessage({ message, onRetry, className = "" }) {
  return (
    <div className={`flex flex-col items-center gap-4 py-12 text-center ${className}`}>
      <div className="w-16 h-16 rounded-full flex items-center justify-center"
        style={{ background: "#FCA5A120", border: "1px solid #FCA5A140" }}>
        <span className="text-2xl">⚠️</span>
      </div>
      <div>
        <p className="text-frost-muted text-sm mb-1">{message || "Đã xảy ra lỗi."}</p>
        {onRetry && (
          <button
            onClick={onRetry}
            className="mt-3 px-5 py-2 rounded-full text-xs font-semibold transition-all hover:scale-105"
            style={{ background: "#FCA5A120", color: "#FCA5A1", border: "1px solid #FCA5A140" }}>
            Thử lại
          </button>
        )}
      </div>
    </div>
  );
}

// ── EmptyState ────────────────────────────────────────────────────────────────
export function EmptyState({ icon = "🗺️", title, subtitle }) {
  return (
    <div className="flex flex-col items-center gap-4 py-16 text-center">
      <span className="text-5xl opacity-30">{icon}</span>
      <div>
        <p className="text-frost-muted font-medium">{title}</p>
        {subtitle && <p className="text-frost-dim text-sm mt-1">{subtitle}</p>}
      </div>
    </div>
  );
}

// ── Class-based ErrorBoundary ─────────────────────────────────────────────────
export default class ErrorBoundary extends Component {
  state = { hasError: false, error: null };

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, info) {
    console.error("[ErrorBoundary]", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-screen flex items-center justify-center p-8">
          <div className="max-w-md text-center">
            <span className="text-6xl block mb-6">💥</span>
            <h2 className="font-display text-3xl text-white mb-3">Có lỗi xảy ra</h2>
            <p className="text-frost-dim mb-6 text-sm">
              {this.state.error?.message || "Lỗi không xác định."}
            </p>
            <button
              onClick={() => window.location.reload()}
              className="px-6 py-3 rounded-full font-medium transition-all hover:scale-105"
              style={{ background: "var(--emotion-color)", color: "#0A0B0F" }}>
              Tải lại trang
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
