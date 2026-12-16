from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.CinemaLoginView.as_view(), name="login"),
    path("logout/", views.CinemaLogoutView.as_view(), name="logout"),
    path("register/", views.register, name="register"),
    path("api/me/", views.api_me, name="api_me"),
]
