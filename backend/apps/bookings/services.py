"""Business logic services for the bookings app."""

from django.contrib.auth import get_user_model
from django.db import transaction

from apps.bookings.models import Booking
from apps.common.exceptions import BadRequestError, NotFoundError
from apps.events.models import Event

User = get_user_model()


def book_tickets(*, user: User, event_id: int, tickets: int) -> Booking:
    """Atomically book tickets for an upcoming event with row-level locking."""
    with transaction.atomic():
        event = Event.objects.select_for_update().filter(pk=event_id).first()
        if event is None:
            raise NotFoundError(f"Event with id {event_id} was not found.")

        if event.has_started:
            raise BadRequestError(
                "Cannot book tickets for an event that has already started.",
                code="event_already_started",
            )

        if tickets > event.seats_available:
            raise BadRequestError(
                f"Only {event.seats_available} seat(s) available.",
                code="insufficient_seats",
                details={"tickets": [f"Only {event.seats_available} seat(s) available."]},
            )

        event.seats_available -= tickets
        event.save(update_fields=["seats_available", "updated_at"])

        total_price = event.ticket_price * tickets
        return Booking.objects.create(
            user=user,
            event=event,
            tickets=tickets,
            total_price=total_price,
            status=Booking.Status.CONFIRMED,
        )
