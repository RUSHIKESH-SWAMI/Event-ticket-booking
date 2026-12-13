"""Root URL configuration for the Event Ticket Booking project."""

from django.contrib import admin
from django.urls import path

urlpatterns = [
    path("admin/", admin.site.urls),
]
