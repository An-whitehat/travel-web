"""
apps/images/providers.py
─────────────────────────
Pluggable image generation providers.
Thêm provider mới chỉ cần kế thừa BaseImageProvider.
"""
import logging
import requests
from abc import ABC, abstractmethod
from django.conf import settings

logger = logging.getLogger(__name__)


# ─── Base Provider ───────────────────────────────────────────────────────────
class BaseImageProvider(ABC):
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> dict:
        """
        Returns:
            {
                "image_url": str | None,
                "prompt_used": str,
                "provider": str,
                "error": str | None,
            }
        """
        ...


# ─── None / Disabled ─────────────────────────────────────────────────────────
class NoneProvider(BaseImageProvider):
    def generate(self, prompt: str, **kwargs) -> dict:
        return {
            "image_url":   None,
            "prompt_used": prompt,
            "provider":    "none",
            "error":       "Image generation chưa được cấu hình. Set IMAGE_PROVIDER trong .env",
        }


# ─── OpenAI DALL-E ───────────────────────────────────────────────────────────
class OpenAIProvider(BaseImageProvider):
    def generate(self, prompt: str, **kwargs) -> dict:
        try:
            from openai import OpenAI   # lazy import
            client   = OpenAI(api_key=settings.OPENAI_API_KEY)
            size     = kwargs.get("size", "1792x1024")
            quality  = kwargs.get("quality", "standard")

            response = client.images.generate(
                model="dall-e-3",
                prompt=prompt,
                size=size,
                quality=quality,
                n=1,
            )
            return {
                "image_url":      response.data[0].url,
                "prompt_used":    response.data[0].revised_prompt or prompt,
                "provider":       "openai_dalle3",
                "error":          None,
            }
        except Exception as e:
            logger.error("OpenAI generation failed: %s", e)
            return {"image_url": None, "prompt_used": prompt, "provider": "openai_dalle3", "error": str(e)}


# ─── Stable Diffusion (local AUTOMATIC1111 API) ──────────────────────────────
class StableDiffusionProvider(BaseImageProvider):
    def generate(self, prompt: str, **kwargs) -> dict:
        try:
            payload = {
                "prompt":          prompt,
                "negative_prompt": "ugly, blurry, low quality, watermark, text",
                "steps":           25,
                "width":           768,
                "height":          512,
                "cfg_scale":       7,
                "sampler_name":    "DPM++ 2M Karras",
            }
            response = requests.post(
                f"{settings.SD_API_URL}/sdapi/v1/txt2img",
                json=payload,
                timeout=120,
            )
            response.raise_for_status()
            data = response.json()

            import base64
            img_b64 = data["images"][0]
            return {
                "image_url":   None,
                "image_b64":   img_b64,        # Frontend cần xử lý base64
                "prompt_used": prompt,
                "provider":    "stable_diffusion",
                "error":       None,
            }
        except Exception as e:
            logger.error("Stable Diffusion generation failed: %s", e)
            return {"image_url": None, "prompt_used": prompt, "provider": "stable_diffusion", "error": str(e)}


# ─── Unsplash (placeholder ảnh thật từ API) ──────────────────────────────────
# ─── Unsplash Provider (Stock Photo) ─────────────────────────────────────
class UnsplashProvider(BaseImageProvider):
    def generate(self, prompt: str, **kwargs) -> dict:
        try:
            place_name = kwargs.get("place_name", "").strip()
            emotion    = kwargs.get("emotion", "").strip()

            query = f"{place_name} Vietnam"
            if emotion:
                query += f" {emotion} landscape"

            response = requests.get(
                "https://api.unsplash.com/search/photos",
                params={
                    "query": query,
                    "per_page": 1,
                    "orientation": "landscape",
                    "content_filter": "high",
                },
                headers={"Authorization": f"Client-ID {settings.UNSPLASH_ACCESS_KEY}"},
                timeout=15,
            )

            # === Xử lý lỗi rate limit ===
            if response.status_code == 429:
                return {
                    "image_url": None,
                    "prompt_used": query,
                    "provider": "unsplash",
                    "error": "Unsplash tạm hết lượt tìm ảnh. Vui lòng thử lại sau 30-60 phút."
                }

            # === Xử lý lỗi Unauthorized (key sai) ===
            if response.status_code == 401:
                return {
                    "image_url": None,
                    "prompt_used": query,
                    "provider": "unsplash",
                    "error": "Unsplash Access Key không hợp lệ. Vui lòng tạo key mới tại unsplash.com/developers"
                }

            response.raise_for_status()
            data = response.json()

            if not data.get("results"):
                return {
                    "image_url": None,
                    "prompt_used": query,
                    "provider": "unsplash",
                    "error": f"Không tìm thấy ảnh cho từ khóa: {query}"
                }

            photo = data["results"][0]

            return {
                "image_url": photo["urls"]["regular"],      # ảnh vừa, load nhanh
                "thumb_url": photo["urls"].get("thumb"),
                "full_url":  photo["urls"].get("full"),
                "prompt_used": query,
                "provider": "unsplash",
                "credit": {
                    "photographer": photo["user"]["name"],
                    "profile_url": photo["user"]["links"]["html"],
                },
                "error": None,
            }

        except Exception as e:
            logger.error(f"Unsplash error: {e}", exc_info=True)
            return {
                "image_url": None,
                "prompt_used": prompt,
                "provider": "unsplash",
                "error": f"Lỗi khi lấy ảnh Unsplash: {str(e)}"
            }


# ─── Provider Factory ─────────────────────────────────────────────────────────
PROVIDERS = {
    "none":             NoneProvider,
    "openai":           OpenAIProvider,
    "stablediffusion":  StableDiffusionProvider,
    "unsplash":         UnsplashProvider,
}

def get_provider() -> BaseImageProvider:
    """Trả về provider instance dựa trên IMAGE_PROVIDER trong settings."""
    key = (settings.IMAGE_PROVIDER or "none").lower().replace("-", "")
    cls = PROVIDERS.get(key, NoneProvider)
    logger.info("Using image provider: %s", cls.__name__)
    return cls()
