from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TransactionTestCase
from django.urls import reverse

from bookings.models import Booking
from bookings.services import SeatAlreadyBooked, book_seat
from movies.models import Movie
from showtimes.models import Room, Seat, ShowSeat, Showtime

User = get_user_model()


class ProjectSetupSmokeTest(SimpleTestCase):
    """Basic smoke check that the skeleton boots and serves the home route."""

    def test_home_page_returns_200(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Cinema Ticket Booking System")


class BookingFunctionalTests(TransactionTestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username="user_a", password="Password@123")
        self.user_b = User.objects.create_user(username="user_b", password="Password@123")

        self.movie = Movie.objects.create(
            title="Test Movie",
            description="Concurrency test movie",
            duration=120,
        )
        self.room = Room.objects.create(name="Hall 1")
        self.seat_a05 = Seat.objects.create(
            room=self.room,
            seat_number="A05",
            seat_type="STANDARD",
        )
        self.showtime = Showtime.objects.create(
            movie=self.movie,
            room=self.room,
            start_time="2026-12-20T18:00:00Z",
        )
        self.showseat_a05 = ShowSeat.objects.create(
            showtime=self.showtime,
            seat=self.seat_a05,
            status="AVAILABLE",
            price=90000,
        )

    def test_tc01_book_available_seat(self):
        booking = book_seat(self.user_a, self.showseat_a05.id)
        self.showseat_a05.refresh_from_db()

        self.assertEqual(booking.status, "CONFIRMED")
        self.assertEqual(self.showseat_a05.status, "BOOKED")
        self.assertEqual(
            Booking.objects.filter(showseat=self.showseat_a05, status="CONFIRMED").count(),
            1,
        )

    def test_tc02_book_already_booked_seat(self):
        book_seat(self.user_a, self.showseat_a05.id)

        with self.assertRaises((SeatAlreadyBooked, ValidationError, ValueError)):
            book_seat(self.user_b, self.showseat_a05.id)

        self.assertEqual(
            Booking.objects.filter(showseat=self.showseat_a05, status="CONFIRMED").count(),
            1,
        )

    def test_tc06_rollback_on_mid_transaction_error(self):
        with patch.object(ShowSeat, "save", side_effect=RuntimeError("Simulated failure")):
            with self.assertRaises(RuntimeError):
                book_seat(self.user_a, self.showseat_a05.id)

        self.showseat_a05.refresh_from_db()
        self.assertEqual(self.showseat_a05.status, "AVAILABLE")
        self.assertEqual(Booking.objects.filter(showseat=self.showseat_a05).count(), 0)

    def test_api_book_requires_login_and_accepts_json(self):
        url = reverse("bookings:api_book_seat") if "bookings" in [
            ns for ns in []
        ] else "/bookings/api/book/"

        unauth_resp = self.client.post(
            url,
            data={"showseat_id": self.showseat_a05.id},
            content_type="application/json",
        )
        self.assertIn(unauth_resp.status_code, (302, 401, 403))

        self.client.force_login(self.user_a)
        ok_resp = self.client.post(
            url,
            data={"showseat_id": self.showseat_a05.id},
            content_type="application/json",
        )
        self.assertIn(ok_resp.status_code, (200, 201))

        dup_resp = self.client.post(
            url,
            data={"showseat_id": self.showseat_a05.id},
            content_type="application/json",
        )
        self.assertIn(dup_resp.status_code, (400, 409, 422))