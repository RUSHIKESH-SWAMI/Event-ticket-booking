"""App configuration for the bookings app."""

from django.apps import AppConfig


class BookingsConfig(AppConfig):
    """Configuration for ticket bookings and cancellations."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.bookings"
