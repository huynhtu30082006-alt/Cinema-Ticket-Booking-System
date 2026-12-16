from django.urls import path

from . import views

app_name = "showtimes"

urlpatterns = [
    path("", views.showtime_list, name="list"),
    path("<int:pk>/", views.showtime_detail, name="detail"),
    path("api/", views.api_showtime_list, name="api_list"),
    path("api/<int:pk>/", views.api_showtime_detail, name="api_detail"),
    path("api/<int:pk>/seats/", views.api_showtime_seats, name="api_seats"),
]
