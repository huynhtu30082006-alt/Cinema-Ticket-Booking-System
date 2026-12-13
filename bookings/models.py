from django.conf import settings
from django.db import models
from django.db.models import Q


class Booking(models.Model):
    class Status(models.TextChoices):
        CONFIRMED = "CONFIRMED", "Confirmed"
        CANCELLED = "CANCELLED", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings"
    )
    showseat = models.ForeignKey(
        "showtimes.ShowSeat", on_delete=models.PROTECT, related_name="bookings"
    )
    booking_time = models.DateTimeField(auto_now_add=True)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.CONFIRMED
    )

    class Meta:
        constraints = [
            # At most one CONFIRMED booking per ShowSeat
            models.UniqueConstraint(
                fields=["showseat"],
                condition=Q(status="CONFIRMED"),
                name="uniq_confirmed_booking_per_showseat",
            ),
            models.CheckConstraint(
                condition=Q(status__in=["CONFIRMED", "CANCELLED"]),
                name="booking_valid_status",
            ),
        ]

    def __str__(self):
        return f"#{self.pk} {self.user} - {self.showseat} [{self.status}]"
