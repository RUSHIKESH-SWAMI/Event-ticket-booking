"""App configuration for the events app."""

from django.apps import AppConfig


class EventsConfig(AppConfig):
    """Configuration for event management and search."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.events"
