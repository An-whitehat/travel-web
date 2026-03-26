/**
 * src/components/ReviewModal/ReviewModal.jsx
 * Popup review khi click vào địa điểm/hoạt động
 */
import { useState, useEffect } from "react";
import { reviewsService } from "../../api/services";

const EMOTIONS = ["Căng thẳng", "Cô đơn", "Bình yên thanh tịnh"];

export default function ReviewModal({ item, onClose }) {
  const [form, setForm] = useState({
    ten_nguoi_dung: "",
    cam_xuc_khi_den: EMOTIONS[0],
    so_sao: 5,
    comment: "",
  });
  const [reviews, setReviews]   = useState([]);
  const [stats, setStats]       = useState({ tong_review: 0, sao_trung_binh: 0 });
  const [loading, setLoading]   = useState(false);
  const [success, setSuccess]   = useState(false);
  const [error, setError]       = useState("");

  // Lấy reviews hiện có
  useEffect(() => {
    if (!item) return;
    reviewsService.getReviews(item.tên || item.name).then(res => {
      setReviews(res.data.reviews || []);
      setStats(res.data.stats   || {});
    }).catch(() => {});
  }, [item]);

  if (!item) return null;

  const handleSubmit = async () => {
    if (!form.ten_nguoi_dung.trim()) {
      setError("Vui lòng nhập tên của bạn!");
      return;
    }
    setLoading(true);
    setError("");
    try {
      await reviewsService.submitReview({
        ten_nguoi_dung:  form.ten_nguoi_dung,
        ten_dia_diem:    item.tên || item.name,
        loai_doi_tuong:  item.result_type === "hoat_dong" ? "hoat_dong" : "dia_diem",
        cam_xuc_khi_den: form.cam_xuc_khi_den,
        so_sao:          form.so_sao,
        comment:         form.comment,
      });
      setSuccess(true);
      // Reload reviews
      const res = await reviewsService.getReviews(item.tên || item.name);
      setReviews(res.data.reviews || []);
      setStats(res.data.stats     || {});
    } catch {
      setError("Có lỗi xảy ra, thử lại sau!");
    }
    setLoading(false);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4"
      style={{ background: "rgba(0,0,0,0.7)" }}
      onClick={e => e.target === e.currentTarget && onClose()}>

      <div className="relative w-full max-w-lg rounded-2xl overflow-y-auto max-h-[90vh]"
        style={{ background: "#0f1117", border: "1px solid rgba(255,255,255,0.1)" }}>

        {/* Header */}
        <div className="p-6 border-b" style={{ borderColor: "rgba(255,255,255,0.08)" }}>
          <button onClick={onClose}
            className="absolute top-4 right-4 text-gray-400 hover:text-white text-xl">✕</button>
          <h2 className="text-xl font-bold text-white">{item.tên || item.name}</h2>
          <p className="text-sm text-gray-400 mt-1">
            {item.result_type === "hoat_dong" ? "🏃 Hoạt động" : "📍 Địa điểm"}
            {item.dia_diem && ` • ${item.dia_diem.tên}`}
          </p>
          {/* Stats */}
          <div className="flex items-center gap-3 mt-3">
            <span className="text-yellow-400 text-lg">{"⭐".repeat(Math.round(stats.sao_trung_binh || 0))}</span>
            <span className="text-white font-bold">{stats.sao_trung_binh || 0}</span>
            <span className="text-gray-400 text-sm">({stats.tong_review || 0} reviews)</span>
          </div>
        </div>

        {/* Form review */}
        <div className="p-6 border-b" style={{ borderColor: "rgba(255,255,255,0.08)" }}>
          <h3 className="text-white font-semibold mb-4">📝 Viết review</h3>

          {success ? (
            <div className="text-center py-4">
              <p className="text-green-400 text-lg">🎉 Cảm ơn bạn đã review!</p>
              <p className="text-gray-400 text-sm mt-1">Data đã được cập nhật vào graph</p>
              <button onClick={() => setSuccess(false)}
                className="mt-3 text-sm text-blue-400 hover:text-blue-300">
                Viết thêm review
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {/* Tên */}
              <div>
                <label className="text-gray-400 text-sm mb-1 block">Tên của bạn</label>
                <input
                  className="w-full px-3 py-2 rounded-lg text-white text-sm"
                  style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
                  placeholder="Nhập tên..."
                  value={form.ten_nguoi_dung}
                  onChange={e => setForm({ ...form, ten_nguoi_dung: e.target.value })}
                />
              </div>

              {/* Cảm xúc */}
              <div>
                <label className="text-gray-400 text-sm mb-1 block">Cảm xúc khi đến</label>
                <select
                  className="w-full px-3 py-2 rounded-lg text-white text-sm"
                  style={{ background: "#1a1d27", border: "1px solid rgba(255,255,255,0.1)" }}
                  value={form.cam_xuc_khi_den}
                  onChange={e => setForm({ ...form, cam_xuc_khi_den: e.target.value })}>
                  {EMOTIONS.map(e => <option key={e} value={e}>{e}</option>)}
                </select>
              </div>

              {/* Sao */}
              <div>
                <label className="text-gray-400 text-sm mb-1 block">Đánh giá</label>
                <div className="flex gap-2">
                  {[1,2,3,4,5].map(s => (
                    <button key={s} onClick={() => setForm({ ...form, so_sao: s })}
                      className="text-2xl transition-transform hover:scale-110">
                      {s <= form.so_sao ? "⭐" : "☆"}
                    </button>
                  ))}
                </div>
              </div>

              {/* Comment */}
              <div>
                <label className="text-gray-400 text-sm mb-1 block">Nhận xét</label>
                <textarea
                  className="w-full px-3 py-2 rounded-lg text-white text-sm resize-none"
                  style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
                  placeholder="Chia sẻ trải nghiệm của bạn..."
                  rows={3}
                  value={form.comment}
                  onChange={e => setForm({ ...form, comment: e.target.value })}
                />
              </div>

              {error && <p className="text-red-400 text-sm">{error}</p>}

              <button onClick={handleSubmit} disabled={loading}
                className="w-full py-2 rounded-lg font-semibold text-white transition-all"
                style={{ background: loading ? "#333" : "linear-gradient(135deg, #6366f1, #8b5cf6)" }}>
                {loading ? "Đang lưu..." : "Gửi Review"}
              </button>
            </div>
          )}
        </div>

        {/* Danh sách reviews */}
        {reviews.length > 0 && (
          <div className="p-6">
            <h3 className="text-white font-semibold mb-4">💬 Reviews gần đây</h3>
            <div className="space-y-3">
              {reviews.map((r, i) => (
                <div key={i} className="p-3 rounded-lg"
                  style={{ background: "rgba(255,255,255,0.05)" }}>
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-white font-medium text-sm">{r.nguoi_dung}</span>
                    <span className="text-yellow-400 text-sm">{"⭐".repeat(r.so_sao)}</span>
                  </div>
                  <p className="text-gray-400 text-xs mb-1">Cảm xúc: {r.cam_xuc}</p>
                  {r.comment && <p className="text-gray-300 text-sm">"{r.comment}"</p>}
                  <p className="text-gray-500 text-xs mt-1">{r.ngay}</p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}