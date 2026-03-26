"""
apps/users/models.py
"""
from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user - có thể thêm field sau."""
    email = models.EmailField(unique=True)

    # Lịch sử tìm kiếm (lưu dưới dạng JSON)
    search_history = models.JSONField(default=list, blank=True)

    USERNAME_FIELD  = "email"
    REQUIRED_FIELDS = ["username"]

    class Meta:
        verbose_name = "Người dùng"

    def add_to_history(self, emotion: str, place_ids: list):
        """Thêm session tìm kiếm vào history (giữ 20 gần nhất)."""
        from django.utils import timezone
        self.search_history = ([{
            "emotion":   emotion,
            "place_ids": place_ids,
            "timestamp": timezone.now().isoformat(),
        }] + self.search_history)[:20]
        self.save(update_fields=["search_history"])
