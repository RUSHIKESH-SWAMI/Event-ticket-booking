"""Business logic services for the events app."""

from datetime import datetime
from decimal import Decimal

from apps.events.models import Event


def create_event(
    *,
    event_code: str,
    name: str,
    venue: str,
    category: str,
    date_time: datetime,
    ticket_price: Decimal,
    seats_available: int,
) -> Event:
    """Persist a new event with normalized event_code."""
    return Event.objects.create(
        event_code=event_code.strip().upper(),
        name=name,
        venue=venue,
        category=category,
        date_time=date_time,
        ticket_price=ticket_price,
        seats_available=seats_available,
    )
