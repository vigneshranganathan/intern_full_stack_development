"""Tests for the qa app: models and views."""

from unittest.mock import patch

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Answer, Question


class QuestionModelTests(TestCase):
    def test_hash_is_normalized(self):
        """Two differently-cased/whitespaced questions hash the same."""
        self.assertEqual(
            Question.compute_hash("  Explain   Transformers.  "),
            Question.compute_hash("explain transformers."),
        )

    def test_save_sets_hash(self):
        user = User.objects.create_user(username="u1", password="pass12345")
        q = Question.objects.create(user=user, text="What is a transformer?")
        self.assertEqual(q.question_hash, Question.compute_hash("What is a transformer?"))


class AskQuestionViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="student", password="pass12345")

    def test_requires_login(self):
        response = self.client.get(reverse("qa:ask_question"))
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response.url)

    @patch("qa.views.generate_answer")
    def test_new_question_calls_gemini(self, mock_generate):
        mock_generate.return_value = "A transformer transfers energy via mutual induction."
        self.client.login(username="student", password="pass12345")
        response = self.client.post(
            reverse("qa:ask_question"),
            {"question": "Explain the working principle of a transformer."},
        )
        self.assertEqual(response.status_code, 200)
        mock_generate.assert_called_once()
        self.assertEqual(Question.objects.count(), 1)
        self.assertEqual(Answer.objects.filter(source="gemini").count(), 1)

    @patch("qa.views.generate_answer")
    def test_duplicate_question_reuses_answer(self, mock_generate):
        mock_generate.return_value = "Cached answer text."
        self.client.login(username="student", password="pass12345")
        self.client.post(
            reverse("qa:ask_question"),
            {"question": "Explain the working principle of a transformer."},
        )
        mock_generate.reset_mock()
        response = self.client.post(
            reverse("qa:ask_question"),
            {"question": "  EXPLAIN the working principle of a transformer.  "},
        )
        self.assertEqual(response.status_code, 200)
        mock_generate.assert_not_called()
        self.assertEqual(Answer.objects.filter(source="cache").count(), 1)
