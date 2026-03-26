import { useState, useEffect } from "react";
import axios from "axios";

const API = "http://localhost:8000/api/v1/admin";
const PASSWORD = "admin2025";
const headers = { "X-Admin-Password": PASSWORD };

const TABS = ["Tong quan", "Dia diem", "Hoat dong", "Cam xuc", "Relationship"];
const LABEL_OPTIONS = [
  { value: "dia_diem", label: "Dia diem" },
  { value: "hoat_dong", label: "Hoat dong" },
  { value: "cam_xuc", label: "Cam xuc" },
  { value: "nguoi_dung", label: "Nguoi dung" },
];
const REL_OPTIONS = [
  "Giai_Toa_Cam_Xuc",
  "Phu_Hop_Voi",
  "Cung_Phu_Hop_Voi",
  "Tao_Cam_Xuc",
  "DIEN_RA_TAI",
  "Thoa_Man_Nhu_Cau",
  "GOI_Y_CHO",
  "GOI_Y_HOAT_DONG",
  "DA_TRAI_NGHIEM"
];

export default function AdminPage() {
  const [tab, setTab] = useState(0);
  const [summary, setSummary] = useState(null);
  const [msg, setMsg] = useState("");
  const [error, setError] = useState("");
  const [emotions, setEmotions] = useState([]);
  const [diaDiem, setDiaDiem] = useState({ ten: "", mo_ta: "", cam_xuc: [] });
  const [hoatDong, setHoatDong] = useState({ ten: "", mo_ta: "", dia_diem: "", cam_xuc: [] });
  const [camXuc, setCamXuc] = useState({ loai: "" });
  const [rel, setRel] = useState({ tu_node: "", loai_tu: "dia_diem", den_node: "", loai_den: "cam_xuc", relationship: "Giai_Toa_Cam_Xuc" });

  useEffect(() => {
    axios.get(`${API}/graph-summary/`, { headers }).then(r => setSummary(r.data)).catch(() => {});
  }, [tab]);

  useEffect(() => {
    axios.get("http://localhost:8000/api/v1/emotions/").then(r => {
      const list = r.data.data || [];
      setEmotions(list.map(e => e.name || e.loai || e.id));
    }).catch(() => {});
  }, []);

  const notify = (ok, text) => {
    if (ok) { setMsg(text); setError(""); }
    else { setError(text); setMsg(""); }
    setTimeout(() => { setMsg(""); setError(""); }, 4000);
  };

  const submitDiaDiem = async () => {
    try {
      const r = await axios.post(`${API}/add-dia-diem/`, diaDiem, { headers });
      notify(true, r.data.message);
      setDiaDiem({ ten: "", mo_ta: "", cam_xuc: [] });
    } catch { notify(false, "Loi khi them dia diem!"); }
  };

  const submitHoatDong = async () => {
    try {
      const r = await axios.post(`${API}/add-hoat-dong/`, hoatDong, { headers });
      notify(true, r.data.message);
      setHoatDong({ ten: "", mo_ta: "", dia_diem: "", cam_xuc: [] });
    } catch { notify(false, "Loi khi them hoat dong!"); }
  };

  const submitCamXuc = async () => {
    try {
      const r = await axios.post(`${API}/add-cam-xuc/`, camXuc, { headers });
      notify(true, r.data.message);
      setCamXuc({ loai: "" });
      const res = await axios.get("http://localhost:8000/api/v1/emotions/");
      const list = res.data.data || [];
      setEmotions(list.map(e => e.name || e.loai || e.id));
    } catch { notify(false, "Loi khi them cam xuc!"); }
  };

  const submitRel = async () => {
    try {
      const r = await axios.post(`${API}/add-relationship/`, rel, { headers });
      notify(true, r.data.message);
    } catch { notify(false, "Loi khi tao relationship!"); }
  };

  const toggleEmotion = (current, setter, val) => {
    setter(prev => ({
      ...prev,
      cam_xuc: prev.cam_xuc.includes(val)
        ? prev.cam_xuc.filter(e => e !== val)
        : [...prev.cam_xuc, val]
    }));
  };

  return (
    <div className="min-h-screen pt-20 px-6 pb-12 max-w-4xl mx-auto">
      <h1 className="text-3xl font-bold text-white mb-2">Admin Panel</h1>
      <p className="text-gray-400 text-sm mb-8">Quan tri Knowledge Graph Neo4j</p>

      <div className="flex gap-2 mb-8 flex-wrap">
        {TABS.map((t, i) => (
          <button key={i} onClick={() => setTab(i)}
            className="px-4 py-2 rounded-lg text-sm font-medium transition-all"
            style={{ background: tab === i ? "linear-gradient(135deg,#6366f1,#8b5cf6)" : "rgba(255,255,255,0.08)", color: "white" }}>
            {t}
          </button>
        ))}
      </div>

      {msg && <div className="mb-4 p-3 rounded-lg text-green-300 text-sm" style={{ background: "rgba(34,197,94,0.15)" }}>OK: {msg}</div>}
      {error && <div className="mb-4 p-3 rounded-lg text-red-300 text-sm" style={{ background: "rgba(239,68,68,0.15)" }}>Loi: {error}</div>}

      {tab === 0 && summary && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="p-5 rounded-2xl" style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)" }}>
            <h3 className="text-white font-semibold mb-4">Nodes</h3>
            {summary.nodes.map((n, i) => (
              <div key={i} className="flex justify-between py-1 border-b" style={{ borderColor: "rgba(255,255,255,0.06)" }}>
                <span className="text-gray-300 text-sm">{n.label}</span>
                <span className="text-purple-400 font-mono text-sm">{n.total}</span>
              </div>
            ))}
          </div>
          <div className="p-5 rounded-2xl" style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)" }}>
            <h3 className="text-white font-semibold mb-4">Relationships</h3>
            {summary.relationships.map((r, i) => (
              <div key={i} className="flex justify-between py-1 border-b" style={{ borderColor: "rgba(255,255,255,0.06)" }}>
                <span className="text-gray-300 text-sm">{r.rel}</span>
                <span className="text-cyan-400 font-mono text-sm">{r.total}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {tab === 1 && (
        <div className="p-6 rounded-2xl" style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)" }}>
          <h3 className="text-white font-semibold mb-6">Them dia diem moi</h3>
          <div className="space-y-4">
            <input className="w-full px-3 py-2 rounded-lg text-white text-sm"
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
              placeholder="Ten dia diem..." value={diaDiem.ten}
              onChange={e => setDiaDiem({ ...diaDiem, ten: e.target.value })} />
            <textarea className="w-full px-3 py-2 rounded-lg text-white text-sm resize-none"
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
              rows={3} placeholder="Mo ta..." value={diaDiem.mo_ta}
              onChange={e => setDiaDiem({ ...diaDiem, mo_ta: e.target.value })} />
            <div className="flex gap-2 flex-wrap">
              {emotions.map(e => (
                <button key={e} onClick={() => toggleEmotion(diaDiem.cam_xuc, setDiaDiem, e)}
                  className="px-3 py-1 rounded-full text-xs transition-all"
                  style={{ background: diaDiem.cam_xuc.includes(e) ? "rgba(99,102,241,0.4)" : "rgba(255,255,255,0.08)", color: "white", border: "1px solid rgba(255,255,255,0.1)" }}>
                  {e}
                </button>
              ))}
            </div>
            <button onClick={submitDiaDiem} className="w-full py-2 rounded-xl font-semibold text-white"
              style={{ background: "linear-gradient(135deg,#6366f1,#8b5cf6)" }}>
              Them dia diem
            </button>
          </div>
        </div>
      )}

      {tab === 2 && (
        <div className="p-6 rounded-2xl" style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)" }}>
          <h3 className="text-white font-semibold mb-6">Them hoat dong moi</h3>
          <div className="space-y-4">
            <input className="w-full px-3 py-2 rounded-lg text-white text-sm"
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
              placeholder="Ten hoat dong..." value={hoatDong.ten}
              onChange={e => setHoatDong({ ...hoatDong, ten: e.target.value })} />
            <textarea className="w-full px-3 py-2 rounded-lg text-white text-sm resize-none"
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
              rows={3} placeholder="Mo ta..." value={hoatDong.mo_ta}
              onChange={e => setHoatDong({ ...hoatDong, mo_ta: e.target.value })} />
            <input className="w-full px-3 py-2 rounded-lg text-white text-sm"
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
              placeholder="Dia diem dien ra..." value={hoatDong.dia_diem}
              onChange={e => setHoatDong({ ...hoatDong, dia_diem: e.target.value })} />
            <div className="flex gap-2 flex-wrap">
              {emotions.map(e => (
                <button key={e} onClick={() => toggleEmotion(hoatDong.cam_xuc, setHoatDong, e)}
                  className="px-3 py-1 rounded-full text-xs transition-all"
                  style={{ background: hoatDong.cam_xuc.includes(e) ? "rgba(99,102,241,0.4)" : "rgba(255,255,255,0.08)", color: "white", border: "1px solid rgba(255,255,255,0.1)" }}>
                  {e}
                </button>
              ))}
            </div>
            <button onClick={submitHoatDong} className="w-full py-2 rounded-xl font-semibold text-white"
              style={{ background: "linear-gradient(135deg,#6366f1,#8b5cf6)" }}>
              Them hoat dong
            </button>
          </div>
        </div>
      )}

      {tab === 3 && (
        <div className="p-6 rounded-2xl" style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)" }}>
          <h3 className="text-white font-semibold mb-6">Them cam xuc moi</h3>
          <div className="space-y-4">
            <input className="w-full px-3 py-2 rounded-lg text-white text-sm"
              style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
              placeholder="Loai cam xuc..." value={camXuc.loai}
              onChange={e => setCamXuc({ loai: e.target.value })} />
            <button onClick={submitCamXuc} className="w-full py-2 rounded-xl font-semibold text-white"
              style={{ background: "linear-gradient(135deg,#6366f1,#8b5cf6)" }}>
              Them cam xuc
            </button>
          </div>
        </div>
      )}

      {tab === 4 && (
        <div className="p-6 rounded-2xl" style={{ background: "rgba(255,255,255,0.05)", border: "1px solid rgba(255,255,255,0.1)" }}>
          <h3 className="text-white font-semibold mb-6">Ket noi Relationship</h3>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3">
              <input className="w-full px-3 py-2 rounded-lg text-white text-sm"
                style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
                placeholder="Tu node..." value={rel.tu_node}
                onChange={e => setRel({ ...rel, tu_node: e.target.value })} />
              <select className="w-full px-3 py-2 rounded-lg text-white text-sm"
                style={{ background: "#1a1d27", border: "1px solid rgba(255,255,255,0.1)" }}
                value={rel.loai_tu} onChange={e => setRel({ ...rel, loai_tu: e.target.value })}>
                {LABEL_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
              </select>
            </div>
            <select className="w-full px-3 py-2 rounded-lg text-white text-sm"
              style={{ background: "#1a1d27", border: "1px solid rgba(255,255,255,0.1)" }}
              value={rel.relationship} onChange={e => setRel({ ...rel, relationship: e.target.value })}>
              {REL_OPTIONS.map(r => <option key={r} value={r}>{r}</option>)}
            </select>
            <div className="grid grid-cols-2 gap-3">
              <input className="w-full px-3 py-2 rounded-lg text-white text-sm"
                style={{ background: "rgba(255,255,255,0.08)", border: "1px solid rgba(255,255,255,0.1)" }}
                placeholder="Den node..." value={rel.den_node}
                onChange={e => setRel({ ...rel, den_node: e.target.value })} />
              <select className="w-full px-3 py-2 rounded-lg text-white text-sm"
                style={{ background: "#1a1d27", border: "1px solid rgba(255,255,255,0.1)" }}
                value={rel.loai_den} onChange={e => setRel({ ...rel, loai_den: e.target.value })}>
                {LABEL_OPTIONS.map(o => <option key={o.value} value={o.value}>{o.label}</option>)}
              </select>
            </div>
            <button onClick={submitRel} className="w-full py-2 rounded-xl font-semibold text-white"
              style={{ background: "linear-gradient(135deg,#6366f1,#8b5cf6)" }}>
              Tao Relationship
            </button>
          </div>
        </div>
      )}
    </div>
  );
}