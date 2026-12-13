from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q


class Room(models.Model):
    name = models.CharField(max_length=50, unique=True)

    def __str__(self):
        return self.name


class Seat(models.Model):
    class SeatType(models.TextChoices):
        STANDARD = "STANDARD", "Standard"
        VIP = "VIP", "VIP"

    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="seats")
    seat_number = models.CharField(max_length=5)
    seat_type = models.CharField(
        max_length=10, choices=SeatType.choices, default=SeatType.STANDARD
    )

    class Meta:
        ordering = ["room", "seat_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["room", "seat_number"], name="uniq_seat_per_room"
            )
        ]

    def __str__(self):
        return f"{self.room} - {self.seat_number}"


class Showtime(models.Model):
    movie = models.ForeignKey(
        "movies.Movie", on_delete=models.PROTECT, related_name="showtimes"
    )
    room = models.ForeignKey(Room, on_delete=models.PROTECT, related_name="showtimes")
    start_time = models.DateTimeField()

    class Meta:
        ordering = ["start_time"]
        constraints = [
            models.UniqueConstraint(
                fields=["room", "start_time"], name="uniq_room_start_time"
            )
        ]

    def __str__(self):
        return f"{self.movie} @ {self.start_time:%Y-%m-%d %H:%M} UTC"


class ShowSeat(models.Model):
    class Status(models.TextChoices):
        AVAILABLE = "AVAILABLE", "Available"
        BOOKED = "BOOKED", "Booked"

    showtime = models.ForeignKey(
        Showtime, on_delete=models.PROTECT, related_name="show_seats"
    )
    seat = models.ForeignKey(Seat, on_delete=models.PROTECT, related_name="show_seats")
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.AVAILABLE
    )
    price = models.DecimalField(max_digits=10, decimal_places=0)

    class Meta:
        ordering = ["showtime", "seat"]
        constraints = [
            models.UniqueConstraint(
                fields=["showtime", "seat"], name="uniq_showtime_seat"
            ),
            models.CheckConstraint(
                condition=Q(status__in=["AVAILABLE", "BOOKED"]),
                name="showseat_valid_status",
            ),
            models.CheckConstraint(
                condition=Q(price__gte=0), name="showseat_price_gte_0"
            ),
        ]

    def clean(self):
        if self.showtime_id and self.seat_id and self.seat.room_id != self.showtime.room_id:
            raise ValidationError("This seat does not belong to the showtime's room.")

    def __str__(self):
        return f"{self.showtime} - {self.seat.seat_number} ({self.status})"
