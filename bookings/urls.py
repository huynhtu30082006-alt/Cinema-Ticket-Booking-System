from django.urls import path
from . import views

app_name = 'bookings'

urlpatterns = [
        path('api/book/', views.api_book_seat, name='api_book'),
]
