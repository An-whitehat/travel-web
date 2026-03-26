from django.urls import path
from .views import GenerateImageView, ImageProvidersView

urlpatterns = [
    path("generate/",  GenerateImageView.as_view()),   # POST
    path("providers/", ImageProvidersView.as_view()),  # GET
]
