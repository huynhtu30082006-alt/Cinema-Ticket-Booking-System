from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='home.html'), name='home'),

    # ---- Accounts (Member 3) ----
    path('accounts/', include('accounts.urls')),

    # ---- Movies (Member 3) ----
    path('movies/', include('movies.urls')),

    # ---- Showtimes (Member 3) ----
    path('showtimes/', include('showtimes.urls')),

    # ---- Bookings (Member 4) ----
    path('bookings/', include('bookings.urls')),
]
