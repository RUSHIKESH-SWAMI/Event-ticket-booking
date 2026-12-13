"""Business logic services for the events app."""

from datetime import datetime
from decimal import Decimal

from django.db import IntegrityError, transaction

from apps.bookings.models import Booking
from apps.common.exceptions import ConflictError, NotFoundError
from apps.events.models import Event


def _duplicate_event_code_error(event_code: str) -> ConflictError:
    return ConflictError(
        f"An event with code '{event_code}' already exists.",
        code="duplicate_event_code",
        details={"event_code": [f"An event with code '{event_code}' already exists."]},
    )


def _normalize_and_check_unique_code(
    event_code: str, *, exclude_event_id: int | None = None
) -> str:
    normalized_code = event_code.strip().upper()
    qs = Event.objects.filter(event_code=normalized_code)
    if exclude_event_id is not None:
        qs = qs.exclude(pk=exclude_event_id)
    if qs.exists():
        raise _duplicate_event_code_error(normalized_code)
    return normalized_code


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
    """Persist a new event after verifying case-insensitive event_code uniqueness."""
    normalized_code = _normalize_and_check_unique_code(event_code)
    try:
        return Event.objects.create(
            event_code=normalized_code,
            name=name,
            venue=venue,
            category=category,
            date_time=date_time,
            ticket_price=ticket_price,
            seats_available=seats_available,
        )
    except IntegrityError as exc:
        raise _duplicate_event_code_error(normalized_code) from exc


def update_event(
    event: Event,
    *,
    event_code: str,
    name: str,
    venue: str,
    category: str,
    date_time: datetime,
    ticket_price: Decimal,
    seats_available: int,
) -> Event:
    """Update an existing event while enforcing unique normalized event_code."""
    normalized_code = _normalize_and_check_unique_code(event_code, exclude_event_id=event.id)
    event.event_code = normalized_code
    event.name = name
    event.venue = venue
    event.category = category
    event.date_time = date_time
    event.ticket_price = ticket_price
    event.seats_available = seats_available
    try:
        event.save()
    except IntegrityError as exc:
        raise _duplicate_event_code_error(normalized_code) from exc
    return event


def delete_event(event: Event) -> None:
    """Delete an event unless it has active (confirmed) bookings."""
    with transaction.atomic():
        locked_event = Event.objects.select_for_update().get(pk=event.pk)
        if locked_event.bookings.filter(status=Booking.Status.CONFIRMED).exists():
            raise ConflictError(
                "Event has active bookings.",
                code="event_has_active_bookings",
            )
        locked_event.bookings.filter(status=Booking.Status.CANCELLED).delete()
        locked_event.delete()


def add_seats_to_event(*, event_id: int, seats: int) -> Event:
    """Atomically add seats to an event using row-level locking."""
    with transaction.atomic():
        event = Event.objects.select_for_update().filter(pk=event_id).first()
        if event is None:
            raise NotFoundError(f"Event with id {event_id} was not found.")
        event.seats_available += seats
        event.save(update_fields=["seats_available", "updated_at"])
        return event
