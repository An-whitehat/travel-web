"""
apps/reviews/urls.py
"""
from django.urls import path
from . import views

urlpatterns = [
    path("submit/", views.submit_review, name="submit_review"),
    path("",        views.get_reviews,   {"ten_dia_diem": ""}, name="get_reviews"),
]