from django.urls import path

from . import views

app_name = "movies"

urlpatterns = [
    path("", views.movie_list, name="list"),
    path("<int:pk>/", views.movie_detail, name="detail"),
    path("api/", views.api_movie_list, name="api_list"),
    path("api/<int:pk>/", views.api_movie_detail, name="api_detail"),
]
