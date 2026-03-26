# ✈️ TravelEmotion

> **Hệ thống gợi ý trải nghiệm du lịch dựa trên cảm xúc người dùng**  
> Sử dụng Knowledge Graph (Neo4j) + Generative AI (Unsplash API)

---

## 📖 Giới thiệu

TravelEmotion là hệ thống gợi ý du lịch thông minh, cho phép người dùng nhập cảm xúc hiện tại để nhận gợi ý địa điểm và hoạt động phù hợp. Hệ thống sử dụng **Neo4j Knowledge Graph** để lưu trữ và truy vấn mối quan hệ giữa cảm xúc, địa điểm, hoạt động và người dùng, đồng thời tích hợp **Unsplash API** để sinh ảnh minh họa.

### Tính năng chính
- 🧠 **Knowledge Graph** — Neo4j lưu trữ quan hệ Cảm_Xúc ↔ Địa_Điểm ↔ Hoạt_Động
- 🎨 **Sinh ảnh AI** — Tự động tìm ảnh phù hợp qua Unsplash API
- ✍️ **Review & Self-learning** — Hệ thống tự học từ đánh giá người dùng (≥4 sao → tạo relationship mới)
- 🔧 **Admin Panel** — Quản trị Knowledge Graph realtime
- 👥 **Social Graph** — Gợi ý dựa trên mạng lưới người dùng

---

## 🛠️ Công nghệ sử dụng

| Layer | Công nghệ |
|-------|-----------|
| Frontend | React.js, Tailwind CSS, Zustand, Axios |
| Backend | Django, Django REST Framework |
| Database | Neo4j (Graph Database), SQLite |
| AI/Image | Unsplash API |
| Auth | JWT (SimpleJWT) |

---

## 📁 Cấu trúc project

```
travel_web/
├── travel_emotion_backend/     # Django REST API
│   ├── apps/
│   │   ├── emotions/           # API cảm xúc
│   │   ├── places/             # API địa điểm & gợi ý
│   │   ├── reviews/            # API review
│   │   └── images/             # API sinh ảnh AI
│   ├── admin_panel/            # API quản trị Neo4j
│   ├── config/                 # Settings, URLs
│   ├── utils/                  # Neo4j driver, helpers
│   └── requirements.txt
├── travel_emotion_frontend/    # React App
│   ├── src/
│   │   ├── api/                # Axios, services
│   │   ├── components/         # UI components
│   │   ├── pages/              # Home, Admin
│   │   └── store/              # Zustand state
│   └── package.json
└── start_all.bat               # Script khởi động nhanh
```

---

## ⚙️ Cài đặt & Chạy

### Yêu cầu
- Python 3.10+
- Node.js 18+
- Neo4j Desktop (bolt://localhost:7687)
- Unsplash API Key (đăng ký tại [unsplash.com/developers](https://unsplash.com/developers))

### 1. Clone project
```bash
git clone https://github.com/<your-username>/travel-emotion.git
cd travel-emotion/travel_web
```

### 2. Cấu hình Backend
```bash
cd travel_emotion_backend
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt
```

Tạo file `.env`:
```env
SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your-password
NEO4J_DATABASE=neo4j
CORS_ALLOWED_ORIGINS=http://localhost:3000
IMAGE_PROVIDER=unsplash
UNSPLASH_ACCESS_KEY=your-unsplash-key
```

```bash
python manage.py migrate
python manage.py runserver
```

### 3. Cấu hình Frontend
```bash
cd travel_emotion_frontend
npm install
npm start
```

### 4. Khởi động nhanh (Windows)
1. Mở **Neo4j Desktop** → Start database
2. Double click **`start_all.bat`**
3. Vào `http://localhost:3000`

---

## 🔗 API Endpoints

| Method | Endpoint | Mô tả |
|--------|----------|-------|
| GET | `/api/v1/emotions/` | Danh sách cảm xúc |
| GET | `/api/v1/places/?emotion=...` | Gợi ý theo cảm xúc |
| GET | `/api/v1/places/recommendations/?nguoi=...` | Gợi ý xã hội |
| POST | `/api/v1/reviews/submit/` | Gửi review |
| GET | `/api/v1/reviews/?ten=...` | Xem reviews |
| POST | `/api/v1/images/generate/` | Sinh ảnh AI |
| GET | `/api/v1/admin/graph-summary/` | Tổng quan graph |
| POST | `/api/v1/admin/add-dia-diem/` | Thêm địa điểm |
| POST | `/api/v1/admin/add-hoat-dong/` | Thêm hoạt động |
| POST | `/api/v1/admin/add-relationship/` | Thêm relationship |

**Admin header:** `X-Admin-Password: admin2025`

---

## 🗄️ Neo4j Schema

### Node Labels
| Label | Properties |
|-------|-----------|
| `Cảm_Xúc` | `loai` |
| `Địa_Điểm` | `tên`, `mô_tả` |
| `Hoạt_Động` | `tên`, `mô_tả` |
| `Người_Dùng` | `tên` |
| `Nhu_Cầu` | `tên` |

### Relationships
| Relationship | Từ → Đến |
|-------------|----------|
| `Giải_Tỏa_Cảm_Xúc` | Địa_Điểm/Hoạt_Động → Cảm_Xúc |
| `DIỄN_RA_TẠI` | Hoạt_Động → Địa_Điểm |
| `ĐÃ_TRẢI_NGHIỆM` | Người_Dùng → Địa_Điểm/Hoạt_Động |
| `Phù_Hợp_Với` | Địa_Điểm → Cảm_Xúc |
| `Thỏa_Mãn_Nhu_Cầu` | Địa_Điểm → Nhu_Cầu |

---

## 👥 Thành viên nhóm

| Họ tên | Lớp | Vai trò |
|--------|-----|---------|
| Nguyễn Phước An | 15DHBM02 | Thành viên |
| Nguyễn Thảo Nguyên Anh | 15DHKHDL06 | Thành viên |
| Huỳnh Ngọc Trâm | 15DHKHDL06 | Nhóm trưởng |

**Giảng viên hướng dẫn:** TS. Nguyễn Thị Định  
**Trường:** Đại học Công Thương TP. Hồ Chí Minh  
**Năm học:** 2025-2026

---

## 📄 License

MIT License — Free to use for educational purposes.
