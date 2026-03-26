/**
 * src/api/mockData.js
 * ────────────────────
 * Dữ liệu giả lập đầy đủ để phát triển Frontend
 * mà không cần Backend chạy.
 * Bật bằng: REACT_APP_MOCK_API=true trong .env
 */

export const MOCK_EMOTIONS = [
  { id: "peaceful",    name: "peaceful",    label: "Bình Yên",   label_en: "Peaceful",    emoji: "🌿", color: "#6EE7B7", place_count: 15 },
  { id: "adventurous", name: "adventurous", label: "Phiêu Lưu",  label_en: "Adventurous", emoji: "⛰️", color: "#FCD34D", place_count: 12 },
  { id: "romantic",    name: "romantic",    label: "Lãng Mạn",   label_en: "Romantic",    emoji: "🌸", color: "#F9A8D4", place_count: 10 },
  { id: "energetic",   name: "energetic",   label: "Sôi Động",   label_en: "Energetic",   emoji: "⚡", color: "#67E8F9", place_count: 14 },
  { id: "nostalgic",   name: "nostalgic",   label: "Hoài Niệm",  label_en: "Nostalgic",   emoji: "🍂", color: "#FCA5A1", place_count: 8  },
  { id: "mystical",    name: "mystical",    label: "Huyền Bí",   label_en: "Mystical",    emoji: "🌙", color: "#C4B5FD", place_count: 9  },
];

export const MOCK_PLACES = {
  peaceful: [
    { id: "hoi-an",   name: "Hội An",        city: "Quảng Nam",    country: "Vietnam", description: "Phố cổ yên bình với đèn lồng rực rỡ và những con phố cổ kính ven sông Hoài thơ mộng.", category: "Culture",  rating: 4.9, relevance: 0.97, lat: 15.88, lng: 108.33 },
    { id: "da-lat",   name: "Đà Lạt",        city: "Lâm Đồng",    country: "Vietnam", description: "Thành phố sương mù lãng đãng giữa những đồi thông xanh mướt và hoa dã quỳ vàng rực.",    category: "Nature",   rating: 4.7, relevance: 0.91, lat: 11.94, lng: 108.44 },
    { id: "phu-quoc", name: "Phú Quốc",      city: "Kiên Giang",  country: "Vietnam", description: "Đảo ngọc với bãi biển cát trắng mịn và làn nước biển xanh trong vắt nguyên sơ.",          category: "Beach",    rating: 4.8, relevance: 0.88, lat: 10.29, lng: 103.98 },
  ],
  adventurous: [
    { id: "sa-pa",       name: "Sa Pa",        city: "Lào Cai",     country: "Vietnam", description: "Ruộng bậc thang kỳ vĩ và những chuyến trekking chinh phục đỉnh Fansipan hùng vĩ.",       category: "Mountain", rating: 4.8, relevance: 0.96, lat: 22.33, lng: 103.84 },
    { id: "phong-nha",   name: "Phong Nha",    city: "Quảng Bình",  country: "Vietnam", description: "Hệ thống hang động kỳ bí bậc nhất thế giới — hang Sơn Đoòng huyền thoại đang chờ bạn.", category: "Nature",   rating: 4.9, relevance: 0.94, lat: 17.59, lng: 106.29 },
    { id: "mu-cang-chai",name: "Mù Cang Chải", city: "Yên Bái",     country: "Vietnam", description: "Cao nguyên vàng óng ả mùa lúa chín, cảnh đẹp như tranh thủy mặc.",                       category: "Mountain", rating: 4.7, relevance: 0.89, lat: 21.8,  lng: 104.1  },
  ],
  romantic: [
    { id: "hoi-an-r",  name: "Hội An",     city: "Quảng Nam",   country: "Vietnam", description: "Đêm huyền ảo với ngàn đèn lồng soi bóng xuống dòng sông Hoài lung linh.",           category: "Culture", rating: 4.9, relevance: 0.98, lat: 15.88, lng: 108.33 },
    { id: "tam-coc",   name: "Tam Cốc",    city: "Ninh Bình",   country: "Vietnam", description: "Chèo thuyền nhẹ nhàng giữa núi non hùng vĩ và cánh đồng lúa xanh ngút ngàn.",        category: "Nature",  rating: 4.7, relevance: 0.90, lat: 20.23, lng: 105.94 },
    { id: "da-lat-r",  name: "Đà Lạt",    city: "Lâm Đồng",   country: "Vietnam", description: "Thành phố ngàn hoa lãng mạn với những quán cà phê ấm cúng giữa rừng thông.",         category: "Nature",  rating: 4.8, relevance: 0.87, lat: 11.94, lng: 108.44 },
  ],
  energetic: [
    { id: "hcm",      name: "TP. Hồ Chí Minh", city: "TP.HCM",     country: "Vietnam", description: "Thành phố không ngủ — ẩm thực đường phố sôi động, văn hóa trẻ trung năng động.",  category: "City",   rating: 4.6, relevance: 0.95, lat: 10.78, lng: 106.70 },
    { id: "nha-trang",name: "Nha Trang",        city: "Khánh Hòa",  country: "Vietnam", description: "Thiên đường biển với lặn ngắm san hô, lướt sóng và hàng loạt hoạt động thể thao.", category: "Beach",  rating: 4.7, relevance: 0.92, lat: 12.24, lng: 109.19 },
    { id: "ha-noi",   name: "Hà Nội",           city: "Hà Nội",     country: "Vietnam", description: "Thủ đô nghìn năm sầm uất với phố đêm Tạ Hiện, bún chả và hồ Hoàn Kiếm rực rỡ.", category: "City",   rating: 4.7, relevance: 0.88, lat: 21.03, lng: 105.85 },
  ],
  nostalgic: [
    { id: "hue",        name: "Huế",          city: "TT-Huế",     country: "Vietnam", description: "Cố đô uy nghi với Hoàng Thành, lăng tẩm và điệu hò Huế sâu lắng thiết tha.",       category: "Heritage", rating: 4.8, relevance: 0.96, lat: 16.46, lng: 107.59 },
    { id: "pho-co-hn",  name: "Phố Cổ HN",    city: "Hà Nội",     country: "Vietnam", description: "36 phố phường với kiến trúc Pháp cổ kính, tiệm trà ô long và xe đạp xưa.",          category: "Culture",  rating: 4.7, relevance: 0.91, lat: 21.03, lng: 105.85 },
    { id: "my-son",     name: "Mỹ Sơn",       city: "Quảng Nam",  country: "Vietnam", description: "Thánh địa Chăm Pa ngàn tuổi trầm mặc giữa núi rừng hoang sơ u tịch.",               category: "Heritage", rating: 4.6, relevance: 0.86, lat: 15.76, lng: 108.12 },
  ],
  mystical: [
    { id: "ninh-binh", name: "Ninh Bình",   city: "Ninh Bình",  country: "Vietnam", description: "Hạ Long trên cạn — núi đá vôi hùng vĩ, hang động bí ẩn và mặt hồ gương phản chiếu.", category: "Nature",   rating: 4.8, relevance: 0.95, lat: 20.25, lng: 105.97 },
    { id: "ha-giang",  name: "Hà Giang",    city: "Hà Giang",   country: "Vietnam", description: "Cao nguyên đá Đồng Văn hoang sơ kỳ bí, sương mù bao phủ như cõi tiên giữa trần thế.", category: "Mountain", rating: 4.7, relevance: 0.90, lat: 23.27, lng: 105.36 },
    { id: "cat-ba",    name: "Cát Bà",      city: "Hải Phòng",  country: "Vietnam", description: "Vịnh đêm lung linh huyền ảo, rừng nguyên sinh bí ẩn và hang động ẩn giấu.",           category: "Nature",   rating: 4.6, relevance: 0.85, lat: 20.73, lng: 107.04 },
  ],
};

// Fake image URLs (Unsplash landscape shots)
const FAKE_IMAGES = [
  "https://images.unsplash.com/photo-1528360983277-13d401cdc186?w=1200&q=85",
  "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&q=85",
  "https://images.unsplash.com/photo-1559592413-7cec4d0cae2b?w=1200&q=85",
  "https://images.unsplash.com/photo-1577979749830-f1d742b96791?w=1200&q=85",
  "https://images.unsplash.com/photo-1501854140801-50d01698950b?w=1200&q=85",
  "https://images.unsplash.com/photo-1520637836862-4d197d17c98a?w=1200&q=85",
];

// ── Mock handler ─────────────────────────────────────────────────────────────
const delay = (ms) => new Promise((r) => setTimeout(r, ms));

export const mockHandler = {
  async getEmotions() {
    await delay(400);
    return { data: { success: true, data: MOCK_EMOTIONS, total: MOCK_EMOTIONS.length } };
  },

  async getPlacesByEmotion(emotion, { limit = 10 } = {}) {
    await delay(700);
    const places = (MOCK_PLACES[emotion] || []).slice(0, limit);
    return { data: { success: true, data: places, total: places.length, emotion } };
  },

  async getPlaceDetail(id) {
    await delay(300);
    const all = Object.values(MOCK_PLACES).flat();
    const place = all.find((p) => p.id === id);
    if (!place) throw { status: 404, message: "Địa điểm không tồn tại." };
    return { data: { success: true, data: { ...place, similar_places: [], related_emotions: [] } } };
  },

  async generateImage(placeName, emotion) {
    await delay(2200); // Simulate DALL-E latency
    const url = FAKE_IMAGES[Math.floor(Math.random() * FAKE_IMAGES.length)];
    return {
      data: {
        success:     true,
        image_url:   url,
        prompt_used: `A stunning ${emotion} travel photo of ${placeName}, Vietnam.`,
        provider:    "mock",
      },
    };
  },

  async searchPlaces(q) {
    await delay(400);
    const all = Object.values(MOCK_PLACES).flat();
    const results = all.filter(
      (p) => p.name.toLowerCase().includes(q.toLowerCase()) ||
             p.city.toLowerCase().includes(q.toLowerCase())
    );
    return { data: { success: true, data: results, total: results.length, query: q } };
  },
};
