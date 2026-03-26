# Travel Emotion — Django Backend

## Cấu trúc thư mục

```
travel_emotion_backend/
├── config/
│   ├── settings.py         # Cấu hình Django
│   ├── urls.py             # URL chính
│   └── wsgi.py
├── apps/
│   ├── emotions/           # GET emotions từ Neo4j
│   │   ├── neo4j_service.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── places/             # GET places theo emotion
│   │   ├── neo4j_service.py
│   │   ├── views.py
│   │   └── urls.py
│   ├── images/             # POST generate image
│   │   ├── providers.py    # Pluggable: None / DALL-E / SD / Unsplash
│   │   ├── views.py
│   │   └── urls.py
│   └── users/              # JWT Auth
│       ├── models.py
│       ├── serializers.py
│       ├── views.py
│       └── urls.py
├── utils/
│   ├── neo4j_driver.py     # Singleton + Schema Inspector
│   ├── exceptions.py       # Custom error handler
│   └── health_urls.py      # /api/v1/health/
├── scripts/
│   └── check_neo4j.py      # ← Chạy đầu tiên để verify DB
├── requirements.txt
├── manage.py
└── .env.example
```

---

## Quick Start

```bash
# 1. Clone & setup môi trường
cd travel_emotion_backend
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 2. Cấu hình .env
cp .env.example .env
# Điền NEO4J_URI, NEO4J_PASSWORD vào .env

# 3. Kiểm tra kết nối Neo4j TRƯỚC TIÊN
python scripts/check_neo4j.py
# Script sẽ in ra schema, properties, relationship được detect

# 4. Migrate Django DB (cho User, session)
python manage.py migrate

# 5. Chạy server
python manage.py runserver
```

---

## API Endpoints

| Method | Endpoint | Mô tả | Auth |
|--------|----------|-------|------|
| GET | `/api/v1/health/` | Kiểm tra kết nối Neo4j + schema | ❌ |
| GET | `/api/v1/emotions/` | Tất cả emotions + place_count | ❌ |
| GET | `/api/v1/emotions/<id>/` | Chi tiết 1 emotion | ❌ |
| GET | `/api/v1/places/?emotion=<n>` | Địa điểm theo emotion | ❌ |
| GET | `/api/v1/places/?emotion=<n>&category=Beach` | Có filter category | ❌ |
| GET | `/api/v1/places/?emotion=<n>&limit=5&offset=10` | Phân trang | ❌ |
| GET | `/api/v1/places/search/?q=<keyword>` | Tìm kiếm full-text | ❌ |
| GET | `/api/v1/places/categories/` | Danh sách categories | ❌ |
| GET | `/api/v1/places/top/?limit=6` | Top-rated places | ❌ |
| GET | `/api/v1/places/<id>/` | Chi tiết place + similar | ❌ |
| POST | `/api/v1/images/generate/` | Sinh ảnh AI | ❌ |
| GET | `/api/v1/images/providers/` | Xem/đổi image provider | ❌ |
| POST | `/api/v1/auth/register/` | Đăng ký | ❌ |
| POST | `/api/v1/auth/login/` | Đăng nhập → JWT | ❌ |
| POST | `/api/v1/auth/logout/` | Đăng xuất | ✅ |
| GET | `/api/v1/auth/me/` | Profile người dùng | ✅ |
| POST | `/api/v1/auth/token/refresh/` | Refresh JWT | ❌ |

---

## Cấu hình Image Generation

Trong `.env`, set `IMAGE_PROVIDER`:

```env
# Chưa dùng (trả về hướng dẫn)
IMAGE_PROVIDER=none

# OpenAI DALL-E 3
IMAGE_PROVIDER=openai
OPENAI_API_KEY=sk-...

# Stable Diffusion local (AUTOMATIC1111)
IMAGE_PROVIDER=stablediffusion
SD_API_URL=http://127.0.0.1:7860

# Unsplash (ảnh thật làm placeholder)
IMAGE_PROVIDER=unsplash
UNSPLASH_ACCESS_KEY=...
```

**Đổi provider không cần restart** nếu dùng env runtime.  
Thêm provider mới: kế thừa `BaseImageProvider` trong `apps/images/providers.py`.

---

## Ví dụ API Response

### GET /api/v1/emotions/
```json
{
  "success": true,
  "total": 6,
  "data": [
    { "name": "peaceful", "label": "Bình Yên", "color": "#6EE7B7", "place_count": 15 },
    { "name": "adventurous", "label": "Phiêu Lưu", "place_count": 12 }
  ]
}
```

### GET /api/v1/places/?emotion=peaceful&limit=3
```json
{
  "success": true,
  "emotion": "peaceful",
  "total": 15,
  "data": [
    {
      "id": "hoi-an",
      "name": "Hội An",
      "city": "Quảng Nam",
      "rating": 4.9,
      "category": "Culture",
      "relevance": 0.97
    }
  ]
}
```

### POST /api/v1/images/generate/
```json
// Request
{ "place_name": "Hội An", "emotion": "peaceful", "style": "watercolor" }

// Response
{
  "success": true,
  "image_url": "https://...",
  "prompt_used": "A stunning travel photograph of Hội An...",
  "provider": "openai_dalle3"
}
```

### GET /api/v1/health/
```json
{
  "status": "ok",
  "services": { "django": true, "neo4j": true },
  "neo4j_schema": {
    "node_labels": ["Emotion", "Place", "Category"],
    "emotion_rel_detected": "SUGGESTS",
    "emotion_properties": ["id", "name", "color"],
    "place_properties": ["id", "name", "city", "rating"]
  }
}
```
