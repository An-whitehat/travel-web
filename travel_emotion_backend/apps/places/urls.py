from django.urls import path
from .views import (
    PlacesByEmotionView,
    PlaceDetailView,
    ActivityDetailView,
    RecommendationsView,
    PlaceSearchView,
    FilterOptionsView,
    DacTinhFilterView,
)

urlpatterns = [
    # Main: lấy Địa_Điểm + Hoạt_Động theo Cảm_Xúc
    path("",                        PlacesByEmotionView.as_view()),   # GET ?emotion=Căng thẳng

    # Detail
    path("dia-diem/<str:ten>/",     PlaceDetailView.as_view()),       # GET /dia-diem/Hiệu sách cũ/
    path("hoat-dong/<str:ten>/",    ActivityDetailView.as_view()),    # GET /hoat-dong/Float Therapy/

    # Social graph recommendations
    path("recommendations/",        RecommendationsView.as_view()),   # GET ?nguoi=Phúc

    # Search + Filter
    path("search/",                 PlaceSearchView.as_view()),       # GET ?q=...
    path("filters/",                FilterOptionsView.as_view()),     # GET (all Đặc_Tính + Loại_hình)
    path("dac-tinh/",               DacTinhFilterView.as_view()),     # GET ?ten=Trong nhà
]
