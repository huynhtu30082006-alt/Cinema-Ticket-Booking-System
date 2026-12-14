from unittest import mock

from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import DatabaseError
from django.test import TestCase
from django.urls import reverse

from bookings.models import Booking
from showtimes.models import ShowSeat


class BookingApiTests(TestCase):
    def setUp(self):
        call_command("seed_data", verbosity=0)
        self.a = User.objects.get(username="user_a")
        self.b = User.objects.get(username="user_b")
        self.url = reverse("bookings:api_book")
        self.seat1, self.seat2 = ShowSeat.objects.all()[:2]

    def book(self, user, showseat_id):
        self.client.force_login(user)
        return self.client.post(
            self.url, {"showseat_id": showseat_id}, content_type="application/json"
        )

    def test_tc01_book_available_seat(self):
        r = self.book(self.a, self.seat1.id)
        self.assertEqual(r.status_code, 201)
        self.seat1.refresh_from_db()
        self.assertEqual(self.seat1.status, "BOOKED")
        self.assertEqual(Booking.objects.filter(showseat=self.seat1, status="CONFIRMED").count(), 1)

    def test_tc02_book_already_booked_seat_is_rejected(self):
        self.book(self.a, self.seat1.id)
        r = self.book(self.b, self.seat1.id)
        self.assertEqual(r.status_code, 409)
        self.assertEqual(r.json()["error"], "seat_already_booked")
        self.assertEqual(Booking.objects.filter(showseat=self.seat1).count(), 1)

    def test_tc05_two_users_two_different_seats(self):
        self.assertEqual(self.book(self.a, self.seat1.id).status_code, 201)
        self.assertEqual(self.book(self.b, self.seat2.id).status_code, 201)

    def test_tc06_db_error_rolls_back(self):
        with mock.patch("bookings.services.Booking.objects.create", side_effect=DatabaseError("boom")):
            r = self.book(self.a, self.seat1.id)
        self.assertEqual(r.status_code, 503)
        self.seat1.refresh_from_db()
        self.assertEqual(self.seat1.status, "AVAILABLE")
        self.assertEqual(Booking.objects.count(), 0)

    def test_invalid_showseat_returns_404(self):
        self.assertEqual(self.book(self.a, 999999).status_code, 404)

    def test_bad_input_returns_400(self):
        self.client.force_login(self.a)
        for payload in ({}, {"showseat_id": "abc"}, {"showseat_id": -1}, {"showseat_id": None}):
            r = self.client.post(self.url, payload, content_type="application/json")
            self.assertEqual(r.status_code, 400, payload)

    def test_requires_login(self):
        r = self.client.post(self.url, {"showseat_id": self.seat1.id}, content_type="application/json")
        self.assertEqual(r.status_code, 401)

    def test_get_not_allowed(self):
        self.client.force_login(self.a)
        self.assertEqual(self.client.get(self.url).status_code, 405)