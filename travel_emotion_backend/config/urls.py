from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/v1/", include([
        path("emotions/",  include("apps.emotions.urls")),
        path("places/",    include("apps.places.urls")),
        path("images/",    include("apps.images.urls")),
        path("auth/",      include("apps.users.urls")),
        path("health/",    include("utils.health_urls")),
        path("reviews/",   include("apps.reviews.urls")),
        path("admin/", include("admin_panel.urls")),
    ])),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
