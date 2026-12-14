from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class AuthTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("user_a", password="Demo@12345")

    def test_login_page_renders(self):
        self.assertEqual(self.client.get(reverse("accounts:login")).status_code, 200)

    def test_login_success_and_me_api(self):
        r = self.client.post(reverse("accounts:login"), {"username": "user_a", "password": "Demo@12345"})
        self.assertEqual(r.status_code, 302)
        me = self.client.get(reverse("accounts:api_me"))
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["username"], "user_a")

    def test_login_wrong_password_rejected(self):
        r = self.client.post(reverse("accounts:login"), {"username": "user_a", "password": "wrong"})
        self.assertEqual(r.status_code, 200)  # form re-rendered with errors
        self.assertEqual(self.client.get(reverse("accounts:api_me")).status_code, 401)

    def test_me_requires_login(self):
        r = self.client.get(reverse("accounts:api_me"))
        self.assertEqual(r.status_code, 401)
        self.assertFalse(r.json()["authenticated"])

    def test_logout_requires_post_and_clears_session(self):
        self.client.login(username="user_a", password="Demo@12345")
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        self.client.post(reverse("accounts:logout"))
        self.assertEqual(self.client.get(reverse("accounts:api_me")).status_code, 401)

    def test_register_creates_hashed_user_and_logs_in(self):
        r = self.client.post(
            reverse("accounts:register"),
            {"username": "newbie", "password1": "Str0ng!Pass#42", "password2": "Str0ng!Pass#42"},
        )
        self.assertEqual(r.status_code, 302)
        u = User.objects.get(username="newbie")
        self.assertNotEqual(u.password, "Str0ng!Pass#42")  # hashed, not plain text
        self.assertTrue(u.password.startswith("pbkdf2_"))
        self.assertEqual(self.client.get(reverse("accounts:api_me")).status_code, 200)

    def test_register_rejects_weak_password(self):
        r = self.client.post(
            reverse("accounts:register"),
            {"username": "weak", "password1": "123", "password2": "123"},
        )
        self.assertEqual(r.status_code, 200)
        self.assertFalse(User.objects.filter(username="weak").exists())
