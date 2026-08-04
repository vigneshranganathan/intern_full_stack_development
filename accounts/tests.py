"""Tests for the accounts app: registration and login."""

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class RegistrationTests(TestCase):
    def test_register_creates_user(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "newstudent",
                "email": "newstudent@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="newstudent").exists())

    def test_duplicate_email_rejected(self):
        User.objects.create_user(username="existing", email="dupe@example.com", password="pass12345")
        response = self.client.post(
            reverse("accounts:register"),
            {
                "username": "another",
                "email": "dupe@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertEqual(response.status_code, 200)  # re-rendered with errors
        self.assertFalse(User.objects.filter(username="another").exists())


class LoginTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="student", password="pass12345")

    def test_login_success(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "student", "password": "pass12345"}
        )
        self.assertEqual(response.status_code, 302)

    def test_login_failure(self):
        response = self.client.post(
            reverse("accounts:login"), {"username": "student", "password": "wrongpass"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "correct")
