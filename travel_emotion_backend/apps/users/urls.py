from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import RegisterView, LoginView, ProfileView, LogoutView

urlpatterns = [
    path("register/",      RegisterView.as_view()),         # POST
    path("login/",         LoginView.as_view()),            # POST
    path("logout/",        LogoutView.as_view()),           # POST
    path("me/",            ProfileView.as_view()),          # GET (auth required)
    path("token/refresh/", TokenRefreshView.as_view()),    # POST
]
