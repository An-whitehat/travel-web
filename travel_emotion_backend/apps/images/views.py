"""
apps/images/views.py
"""
import logging
from django.core.cache import cache
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .providers import get_provider

logger = logging.getLogger(__name__)

# Map từ tên cảm xúc tiếng Việt (đúng với schema) → mô tả phong cách ảnh
EMOTION_MOOD_MAP = {
    # Tiếng Việt (schema thực tế)
    "căng thẳng":  "serene escape from stress, soft diffused light, peaceful sanctuary",
    "cô đơn":      "warm intimate atmosphere, candlelight, cozy human connection",
    "bình yên":    "serene, calm, golden hour, tranquil, minimal and pure",
    "sáng tạo":    "vibrant colors, artistic composition, bohemian, inspired energy",
    "kiệt sức":    "restorative, healing nature, soft greens and blues, restful",
    "hoài niệm":   "vintage film grain, warm sepia tones, timeless nostalgic feel",
    # Tiếng Anh (fallback)
    "peaceful":    "serene, calm, tranquil atmosphere, soft golden light",
    "adventurous": "dramatic, epic, bold lighting",
    "romantic":    "warm, intimate, dreamy bokeh, sunset glow",
    "energetic":   "vibrant, colorful, lively, dynamic composition",
    "nostalgic":   "vintage, warm tones, film grain, timeless feel",
    "mystical":    "mysterious, foggy, ethereal, magical blue hour",
}


def build_prompt(
    place_name: str,
    emotion: str,
    loai_hinh: str = "",
    style: str = "photorealistic",
    mo_ta: str = "",
) -> str:
    """
    Tạo prompt AI image dựa trên tên địa điểm/hoạt động và cảm xúc tiếng Việt.
    """
    mood = EMOTION_MOOD_MAP.get(emotion.lower(), f"evoking '{emotion}' atmosphere")
    type_hint = f", {loai_hinh}" if loai_hinh else ""
    desc_hint = f" — {mo_ta}" if mo_ta else ""

    prompt = (
        f"A stunning travel photograph of {place_name}{type_hint}, Vietnam{desc_hint}. "
        f"Mood: {mood}. "
        f"Style: {style}, professional travel photography, "
        f"8K ultra HD, cinematic composition. "
        f"No people, no text, no watermarks."

    )
    return prompt


class GenerateImageView(APIView):
    """
    POST /api/v1/images/generate/

    Body:
        place_name  (required) : tên Địa_Điểm hoặc Hoạt_Động
        emotion     (required) : tên Cảm_Xúc (tiếng Việt OK: 'Căng thẳng')
        loai_hinh   (optional) : Loại_hình từ Địa_Điểm node
        mo_ta       (optional) : mô_tả từ node để làm phong phú prompt
        style       (optional) : photorealistic | watercolor | oil painting | cinematic | dreamy
        place_id    (optional) : tên node (để tracking)
        result_type (optional) : 'dia_diem' | 'hoat_dong'
    """
    def post(self, request):
        place_name  = request.data.get("place_name", "").strip()
        emotion     = request.data.get("emotion", "").strip()
        loai_hinh   = request.data.get("loai_hinh", request.data.get("category", ""))
        mo_ta       = request.data.get("mo_ta", request.data.get("description", ""))
        style       = request.data.get("style", "photorealistic")
        place_id    = request.data.get("place_id")
        result_type = request.data.get("result_type", "dia_diem")

        if not place_name or not emotion:
            return Response(
                {"success": False, "error": "'place_name' và 'emotion' là bắt buộc."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        prompt   = build_prompt(place_name, emotion, loai_hinh, style, mo_ta)
        provider = get_provider()
        # ── Cache check ──────────────────────────────────────────
        cache_key = f"img_{place_name}_{emotion}".replace(" ", "_").lower()
        cached = cache.get(cache_key)
        if cached:
            logger.info("Cache hit: %s", cache_key)
            return Response(cached)
# ─────────────────────────────────────────────────────────


        logger.info(
            "Generating image | provider=%s | place=%s | emotion=%s | type=%s",
            provider.__class__.__name__, place_name, emotion, result_type,
        )

        result = provider.generate(prompt, place_name=place_name, emotion=emotion)

        if result.get("error") and not result.get("image_url"):
            return Response(
                {"success": False, "error": result["error"], "provider": result.get("provider")},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )

        response_data = {
            "success":     True,
            "image_url":   result.get("image_url"),
            "image_b64":   result.get("image_b64"),
            "thumb_url":   result.get("thumb_url"),
            "prompt_used": result.get("prompt_used"),
            "provider":    result.get("provider"),
            "credit":      result.get("credit"),
            "meta": {
                "place_name":  place_name,
                "emotion":     emotion,
                "loai_hinh":   loai_hinh,
                "style":       style,
                "place_id":    place_id,
                "result_type": result_type,
            },
        }

        # Chỉ cache khi có ảnh thật
        if result.get("image_url"):
            cache.set(cache_key, response_data, timeout=86400)  # 24 giờ

        return Response(response_data)
                        


class ImageProvidersView(APIView):
    """GET /api/v1/images/providers/"""
    def get(self, request):
        from django.conf import settings
        return Response({
            "success":          True,
            "active_provider":  settings.IMAGE_PROVIDER,
            "available_providers": [
                {"key": "none",            "label": "Disabled (trả về hướng dẫn)"},
                {"key": "openai",          "label": "OpenAI DALL-E 3",        "requires": "OPENAI_API_KEY"},
                {"key": "stablediffusion", "label": "Stable Diffusion Local", "requires": "SD_API_URL"},
                {"key": "unsplash",        "label": "Unsplash (placeholder)",  "requires": "UNSPLASH_ACCESS_KEY"},
            ],
            "supported_emotions": list(EMOTION_MOOD_MAP.keys()),
        })
