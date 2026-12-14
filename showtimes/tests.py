from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from movies.models import Movie

from .models import Room, Seat, ShowSeat, Showtime


class ShowtimeTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.m1 = Movie.objects.create(title="M1", duration=90)
        cls.m2 = Movie.objects.create(title="M2", duration=90)
        cls.room = Room.objects.create(name="Room 1")
        cls.s1 = Seat.objects.create(room=cls.room, seat_number="A01")
        cls.s2 = Seat.objects.create(room=cls.room, seat_number="A02", seat_type="VIP")
        now = timezone.now()
        cls.st1 = Showtime.objects.create(movie=cls.m1, room=cls.room, start_time=now + timedelta(days=1))
        cls.st2 = Showtime.objects.create(movie=cls.m2, room=cls.room, start_time=now + timedelta(days=2))
        cls.ss1 = ShowSeat.objects.create(showtime=cls.st1, seat=cls.s1, price=70000)
        cls.ss2 = ShowSeat.objects.create(
            showtime=cls.st1, seat=cls.s2, price=100000, status=ShowSeat.Status.BOOKED
        )

    def test_api_list_and_movie_filter(self):
        all_ = self.client.get(reverse("showtimes:api_list")).json()["showtimes"]
        self.assertEqual(len(all_), 2)
        only = self.client.get(reverse("showtimes:api_list"), {"movie": self.m1.pk}).json()["showtimes"]
        self.assertEqual([s["id"] for s in only], [self.st1.id])

    def test_api_list_bad_movie_param(self):
        self.assertEqual(self.client.get(reverse("showtimes:api_list"), {"movie": "abc"}).status_code, 400)

    def test_api_detail_and_404(self):
        self.assertEqual(self.client.get(reverse("showtimes:api_detail", args=[self.st1.pk])).json()["movie"], "M1")
        self.assertEqual(self.client.get(reverse("showtimes:api_detail", args=[9999])).status_code, 404)

    def test_api_seats_shows_status_per_showtime(self):
        data = self.client.get(reverse("showtimes:api_seats", args=[self.st1.pk])).json()
        by_no = {s["seat_number"]: s for s in data["seats"]}
        self.assertEqual(by_no["A01"]["status"], "AVAILABLE")
        self.assertEqual(by_no["A02"]["status"], "BOOKED")
        self.assertEqual(by_no["A01"]["showseat_id"], self.ss1.id)
        self.assertEqual(by_no["A02"]["price"], 100000)

    def test_same_seat_is_free_in_other_showtime(self):
        ShowSeat.objects.create(showtime=self.st2, seat=self.s2, price=100000)
        data = self.client.get(reverse("showtimes:api_seats", args=[self.st2.pk])).json()
        self.assertEqual(data["seats"][0]["status"], "AVAILABLE")

    def test_api_seats_404(self):
        self.assertEqual(self.client.get(reverse("showtimes:api_seats", args=[9999])).status_code, 404)

    def test_seat_map_page(self):
        r = self.client.get(reverse("showtimes:detail", args=[self.st1.pk]))
        self.assertContains(r, "A01")
        self.assertContains(r, "1/2 seats available")

    def test_showtime_list_page(self):
        self.assertContains(self.client.get(reverse("showtimes:list")), "M1")
