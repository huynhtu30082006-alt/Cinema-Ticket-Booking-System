from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from showtimes.models import Room, Showtime

from .models import Movie


class MovieTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.movie = Movie.objects.create(title="Movie A", duration=100, description="desc")
        cls.room = Room.objects.create(name="Room 1")
        now = timezone.now()
        cls.future = Showtime.objects.create(movie=cls.movie, room=cls.room, start_time=now + timedelta(days=1))
        cls.past = Showtime.objects.create(movie=cls.movie, room=cls.room, start_time=now - timedelta(days=1))

    def test_list_pages(self):
        self.assertContains(self.client.get(reverse("movies:list")), "Movie A")

    def test_api_list(self):
        data = self.client.get(reverse("movies:api_list")).json()
        self.assertEqual(data["movies"][0]["title"], "Movie A")
        self.assertEqual(data["movies"][0]["duration"], 100)

    def test_api_detail_only_upcoming_showtimes(self):
        data = self.client.get(reverse("movies:api_detail", args=[self.movie.pk])).json()
        self.assertEqual([s["id"] for s in data["showtimes"]], [self.future.id])

    def test_api_detail_404_is_json(self):
        r = self.client.get(reverse("movies:api_detail", args=[9999]))
        self.assertEqual(r.status_code, 404)
        self.assertIn("error", r.json())

    def test_html_detail_404(self):
        self.assertEqual(self.client.get(reverse("movies:detail", args=[9999])).status_code, 404)

    def test_html_detail(self):
        self.assertContains(self.client.get(reverse("movies:detail", args=[self.movie.pk])), "Select seats")
