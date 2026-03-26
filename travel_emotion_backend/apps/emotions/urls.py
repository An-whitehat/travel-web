from django.urls import path
from .views import EmotionListView, EmotionDetailView

urlpatterns = [
    path("",           EmotionListView.as_view()),         # GET /emotions/
    path("<str:ten>/", EmotionDetailView.as_view()),       # GET /emotions/Căng thẳng/
]
