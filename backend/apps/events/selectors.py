"""Query selectors for the events app."""

from django.db.models import QuerySet
from django.utils import timezone

from apps.common.exceptions import NotFoundError
from apps.events.models import Event


def list_upcoming_events() -> QuerySet[Event]:
    """Return upcoming events (start time strictly in the future) ordered ascending."""
    return Event.objects.filter(date_time__gt=timezone.now()).order_by("date_time")


def get_event_by_id(event_id: int) -> Event:
    """Return an event by primary key or raise NotFoundError."""
    event = Event.objects.filter(pk=event_id).first()
    if event is None:
        raise NotFoundError(f"Event with id {event_id} was not found.")
    return event
