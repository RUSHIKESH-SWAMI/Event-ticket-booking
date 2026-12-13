"""Query selectors for the events app."""

from django.db.models import QuerySet
from django.utils import timezone

from apps.events.models import Event


def list_upcoming_events() -> QuerySet[Event]:
    """Return upcoming events (start time strictly in the future) ordered ascending."""
    return Event.objects.filter(date_time__gt=timezone.now()).order_by("date_time")
