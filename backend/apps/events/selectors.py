"""Query selectors for the events app."""

from datetime import date
from decimal import Decimal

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


def search_upcoming_events(
    *,
    name: str | None = None,
    venue: str | None = None,
    category: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    min_price: Decimal | None = None,
    max_price: Decimal | None = None,
) -> QuerySet[Event]:
    """Filter upcoming events by optional combinable criteria."""
    queryset = list_upcoming_events()
    if name:
        queryset = queryset.filter(name__icontains=name.strip())
    if venue:
        queryset = queryset.filter(venue__icontains=venue.strip())
    if category:
        queryset = queryset.filter(category=category)
    if date_from is not None:
        queryset = queryset.filter(date_time__date__gte=date_from)
    if date_to is not None:
        queryset = queryset.filter(date_time__date__lte=date_to)
    if min_price is not None:
        queryset = queryset.filter(ticket_price__gte=min_price)
    if max_price is not None:
        queryset = queryset.filter(ticket_price__lte=max_price)
    return queryset
