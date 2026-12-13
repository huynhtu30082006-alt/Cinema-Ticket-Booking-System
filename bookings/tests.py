from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import TestCase

from bookings.models import Booking
from showtimes.models import ShowSeat


class ConstraintTests(TestCase):
    def setUp(self):
        call_command("seed_data", verbosity=0)
        from django.contrib.auth.models import User

        self.a = User.objects.get(username="user_a")
        self.b = User.objects.get(username="user_b")
        self.ss = ShowSeat.objects.first()

    def assert_rejected(self, fn):
        with self.assertRaises(IntegrityError), transaction.atomic():
            fn()

    def test_only_one_confirmed_booking(self):
        Booking.objects.create(user=self.a, showseat=self.ss)
        self.assert_rejected(lambda: Booking.objects.create(user=self.b, showseat=self.ss))

    def test_rebook_after_cancel(self):
        Booking.objects.create(user=self.a, showseat=self.ss, status="CANCELLED")
        Booking.objects.create(user=self.b, showseat=self.ss)

    def test_no_duplicate_showseat(self):
        self.assert_rejected(lambda: ShowSeat.objects.create(
            showtime=self.ss.showtime, seat=self.ss.seat, price=1))

    def test_invalid_status(self):
        self.assert_rejected(
            lambda: ShowSeat.objects.filter(pk=self.ss.pk).update(status="ABC"))
