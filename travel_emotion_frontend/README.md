# Travel Emotion — React Frontend

## Cấu trúc thư mục

```
src/
├── api/
│   ├── axiosInstance.js    # Axios + Request/Response Interceptors + JWT auto-refresh
│   ├── mockData.js         # Mock API data (6 emotions × 3 places, fake images)
│   └── services.js         # Centralized API calls (tự động chuyển mock/real)
│
├── components/
│   ├── EmotionInput/       # Text input + autocomplete + emoji grid picker
│   ├── PlaceCard/          # Card địa điểm + AI image + lightbox
│   ├── ImageViewer/        # Generated image card + style picker + lightbox
│   ├── Skeleton/           # Loading skeletons (place card, emotion, image)
│   ├── ErrorBoundary/      # Class ErrorBoundary + ErrorMessage + EmptyState
│   └── Layout/Navbar.jsx   # Fixed navbar + emotion indicator
│
├── pages/
│   └── Home/               # Trang chính: hero + emotion picker + results grid
│
├── store/
│   └── useAppStore.js      # Zustand global state (emotions, places, images, loading)
│
├── hooks/
│   └── index.js            # useEmotions, usePlaces, useGenerateImage
│
└── styles/
    └── globals.css         # Design tokens, glassmorphism, skeleton, animations
```

---

## Quick Start

```bash
# Cài đặt
npm install

# Chạy với Mock API (không cần backend)
npm start
# → REACT_APP_MOCK_API=true tự động bật từ .env.development

# Chạy với backend thật
# Sửa .env.production: REACT_APP_MOCK_API=false
npm run build && serve -s build
```

---

## Tính năng

### Nhập cảm xúc (EmotionInput)
- **Text input** với autocomplete tìm theo tên tiếng Việt/Anh/emoji
- **Emoji grid** — click để chọn, có animation
- Theme màu thay đổi động theo emotion được chọn (CSS variable `--emotion-color`)

### Kết quả địa điểm (PlaceCard)
- Grid 1→2→3 cột responsive
- Skeleton loading trong khi fetch Neo4j
- Relevance bar hiển thị % phù hợp
- Rating ★ lấy từ Neo4j

### Sinh ảnh AI (ImageViewer)
- Nút "Tạo ảnh với AI" per card
- Loading shimmer + spinner trong khi DALL-E xử lý
- Style picker: Thực tế / Điện ảnh / Màu nước / Sơn dầu / Mơ mộng
- Lightbox full-screen khi click ảnh
- Error state với nút retry

### API Layer
- **Axios Interceptors**: auto-attach JWT, auto-refresh khi 401, normalize errors
- **Mock API**: bật bằng `REACT_APP_MOCK_API=true`, giả lập latency thật
- **Error handling**: toast notifications thân thiện cho 401/500/503

---

## Thêm environment

```env
# .env.development (mock)
REACT_APP_API_URL=http://localhost:8000/api/v1
REACT_APP_MOCK_API=true

# .env.production (real backend)
REACT_APP_API_URL=https://your-api.com/api/v1
REACT_APP_MOCK_API=false
```

---

## CORS (Backend đã cấu hình)

Backend Django đã set:
```python
CORS_ALLOWED_ORIGINS = ["http://localhost:3000"]
CORS_ALLOW_CREDENTIALS = True
```

Frontend gọi đến `http://localhost:8000` từ `http://localhost:3000` → không bị block.
