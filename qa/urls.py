"""URL routes for the qa app."""

from django.urls import path

from . import views

app_name = "qa"

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("ask/", views.ask_question, name="ask_question"),
    path("history/", views.question_history, name="history"),
]
