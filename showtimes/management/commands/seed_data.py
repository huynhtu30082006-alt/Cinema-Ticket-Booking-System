from datetime import datetime, timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from movies.models import Movie
from showtimes.models import Room, Seat, ShowSeat, Showtime

PRICES = {"STANDARD": 70000, "VIP": 100000}


class Command(BaseCommand):
    help = "Create sample data (safe to run more than once)"

    @transaction.atomic
    def handle(self, *args, **options):
        room, _ = Room.objects.get_or_create(name="Room 1")
        # Seats A01-E08; rows D and E are VIP
        for row in "ABCDE":
            for n in range(1, 9):
                Seat.objects.get_or_create(
                    room=room,
                    seat_number=f"{row}{n:02d}",
                    defaults={"seat_type": "VIP" if row in "DE" else "STANDARD"},
                )

        movies = [
            Movie.objects.get_or_create(title=t, defaults={"duration": d, "description": s})[0]
            for t, d, s in [
                ("Sample Movie 1", 120, "Demo movie"),
                ("Sample Movie 2", 95, "Demo movie"),
            ]
        ]

        tomorrow = timezone.localdate() + timedelta(days=1)
        for movie, hour in [(movies[0], 10), (movies[0], 14), (movies[1], 19)]:
            start = timezone.make_aware(
                datetime(tomorrow.year, tomorrow.month, tomorrow.day, hour)
            )
            showtime, _ = Showtime.objects.get_or_create(
                room=room, start_time=start, defaults={"movie": movie}
            )
            for seat in room.seats.all():
                ShowSeat.objects.get_or_create(
                    showtime=showtime,
                    seat=seat,
                    defaults={"price": PRICES[seat.seat_type]},
                )

        for name in ("user_a", "user_b"):
            user, created = User.objects.get_or_create(username=name)
            if created:
                user.set_password("Demo@12345")  # demo only
                user.save()

        self.stdout.write(self.style.SUCCESS(
            f"Movies={Movie.objects.count()} Showtimes={Showtime.objects.count()} "
            f"Seats={Seat.objects.count()} ShowSeats={ShowSeat.objects.count()}"
        ))
