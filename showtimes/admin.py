from django.contrib import admin

from .models import Room, Seat, ShowSeat, Showtime

admin.site.register([Room, Seat, Showtime, ShowSeat])
