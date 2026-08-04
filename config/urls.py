"""URL configuration for the Electrical Machines Q&A Platform."""

from django.contrib import admin
from django.urls import include, path

from qa.views import home

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", home, name="home"),
    path("accounts/", include("accounts.urls")),
    path("qa/", include("qa.urls")),
]
