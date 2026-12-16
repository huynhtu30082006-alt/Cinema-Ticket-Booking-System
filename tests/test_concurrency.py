from concurrent.futures import ThreadPoolExecutor
import threading
from django.contrib.auth import get_user_model
from django.db import close_old_connections
from django.test import TransactionTestCase

from bookings.models import Booking
from bookings.services import SeatAlreadyBooked, book_seat
from movies.models import Movie
from showtimes.models import Room, Seat, ShowSeat, Showtime

User = get_user_model()


class BookingConcurrencyTests(TransactionTestCase):
    def setUp(self):
        self.movie = Movie.objects.create(
            title="Concurrency Movie",
            description="PostgreSQL row-lock test",
            duration=120,
        )
        self.room = Room.objects.create(name="Hall Concurrency")
        self.seat_a01 = Seat.objects.create(
            room=self.room,
            seat_number="A01",
            seat_type="STANDARD",
        )
        self.seat_a02 = Seat.objects.create(
            room=self.room,
            seat_number="A02",
            seat_type="STANDARD",
        )
        self.showtime = Showtime.objects.create(
            movie=self.movie,
            room=self.room,
            start_time="2026-12-20T20:00:00Z",
        )
        self.showseat_a01 = ShowSeat.objects.create(
            showtime=self.showtime,
            seat=self.seat_a01,
            status="AVAILABLE",
            price=95000,
        )
        self.showseat_a02 = ShowSeat.objects.create(
            showtime=self.showtime,
            seat=self.seat_a02,
            status="AVAILABLE",
            price=95000,
        )

    def _run_concurrent_bookings(self, users, showseat_id):
        barrier = threading.Barrier(len(users))
        outcomes = []
        lock = threading.Lock()

        def worker(user):
            close_old_connections()
            try:
                barrier.wait(timeout=5)
                booking = book_seat(user, showseat_id)
                with lock:
                    outcomes.append(("OK", user.username, booking.id))
            except Exception as exc:
                with lock:
                    outcomes.append(("ERR", user.username, type(exc).__name__))
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=len(users)) as pool:
            futures = [pool.submit(worker, u) for u in users]
            for f in futures:
                f.result()

        return outcomes

    def test_tc03_two_users_book_same_seat_concurrently(self):
        u1 = User.objects.create_user(username="tc03_u1", password="Password@123")
        u2 = User.objects.create_user(username="tc03_u2", password="Password@123")

        outcomes = self._run_concurrent_bookings([u1, u2], self.showseat_a01.id)
        success_count = sum(1 for item in outcomes if item[0] == "OK")
        fail_count = sum(1 for item in outcomes if item[0] == "ERR")

        self.showseat_a01.refresh_from_db()
        confirmed_bookings = Booking.objects.filter(
            showseat=self.showseat_a01,
            status="CONFIRMED",
        ).count()

        print(f"\n[TC03] outcomes={outcomes}")
        self.assertEqual(success_count, 1)
        self.assertEqual(fail_count, 1)
        self.assertEqual(self.showseat_a01.status, "BOOKED")
        self.assertEqual(confirmed_bookings, 1)

    def test_tc04_multiple_users_book_same_seat_concurrently(self):
        users = [
            User.objects.create_user(username=f"tc04_u{i}", password="Password@123")
            for i in range(6)
        ]

        outcomes = self._run_concurrent_bookings(users, self.showseat_a01.id)
        success_count = sum(1 for item in outcomes if item[0] == "OK")
        fail_count = sum(1 for item in outcomes if item[0] == "ERR")

        self.showseat_a01.refresh_from_db()
        confirmed_bookings = Booking.objects.filter(
            showseat=self.showseat_a01,
            status="CONFIRMED",
        ).count()

        print(f"\n[TC04] outcomes={outcomes}")
        self.assertEqual(success_count, 1)
        self.assertEqual(fail_count, len(users) - 1)
        self.assertEqual(self.showseat_a01.status, "BOOKED")
        self.assertEqual(confirmed_bookings, 1)

    def test_tc05_two_users_book_different_seats_concurrently(self):
        u1 = User.objects.create_user(username="tc05_u1", password="Password@123")
        u2 = User.objects.create_user(username="tc05_u2", password="Password@123")
        barrier = threading.Barrier(2)
        results = []
        lock = threading.Lock()

        def worker(user, showseat_id):
            close_old_connections()
            try:
                barrier.wait(timeout=5)
                booking = book_seat(user, showseat_id)
                with lock:
                    results.append(("OK", user.username, showseat_id, booking.id))
            except Exception as exc:
                with lock:
                    results.append(("ERR", user.username, showseat_id, type(exc).__name__))
            finally:
                close_old_connections()

        with ThreadPoolExecutor(max_workers=2) as pool:
            f1 = pool.submit(worker, u1, self.showseat_a01.id)
            f2 = pool.submit(worker, u2, self.showseat_a02.id)
            f1.result()
            f2.result()

        self.showseat_a01.refresh_from_db()
        self.showseat_a02.refresh_from_db()

        print(f"\n[TC05] results={results}")
        self.assertEqual(sum(1 for r in results if r[0] == "OK"), 2)
        self.assertEqual(self.showseat_a01.status, "BOOKED")
        self.assertEqual(self.showseat_a02.status, "BOOKED")
        self.assertEqual(
            Booking.objects.filter(showseat=self.showseat_a01, status="CONFIRMED").count(),
            1,
        )
        self.assertEqual(
            Booking.objects.filter(showseat=self.showseat_a02, status="CONFIRMED").count(),
            1,
        )