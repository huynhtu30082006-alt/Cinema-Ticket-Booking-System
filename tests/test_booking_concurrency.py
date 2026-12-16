import threading

from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import connection, connections
from django.test import TransactionTestCase

from bookings.models import Booking
from bookings.services import BookingError, book_seat
from showtimes.models import ShowSeat


class ConcurrentBookingTests(TransactionTestCase):
    def setUp(self):
        call_command("seed_data", verbosity=0)
        self.seat = ShowSeat.objects.first()
        self.users = [User.objects.get(username="user_a"), User.objects.get(username="user_b")]
        for i in range(3, 11):
            self.users.append(User.objects.create_user(f"load_user_{i}", password="x"))

    def _race(self, users, showseat_id):
        barrier = threading.Barrier(len(users))
        results = []

        def worker(user):
            try:
                barrier.wait()
                book_seat(user, showseat_id)
                results.append("OK")
            except BookingError as exc:
                results.append(exc.code)
            finally:
                connections.close_all()

        threads = [threading.Thread(target=worker, args=(u,)) for u in users]
        [t.start() for t in threads]
        [t.join() for t in threads]
        return results

    def test_tc03_two_users_same_seat(self):
        self.assertEqual(connection.vendor, "postgresql")
        results = self._race(self.users[:2], self.seat.id)
        self.assertEqual(sorted(results), ["OK", "seat_already_booked"])
        self.assertEqual(Booking.objects.filter(showseat=self.seat, status="CONFIRMED").count(), 1)

    def test_tc04_many_requests_same_seat(self):
        results = self._race(self.users, self.seat.id)
        self.assertEqual(results.count("OK"), 1)
        self.assertEqual(results.count("seat_already_booked"), len(self.users) - 1)
        self.assertEqual(Booking.objects.filter(showseat=self.seat, status="CONFIRMED").count(), 1)
        self.seat.refresh_from_db()
        self.assertEqual(self.seat.status, "BOOKED")