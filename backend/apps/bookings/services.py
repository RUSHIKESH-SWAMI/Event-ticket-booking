"""Business logic services for the bookings app."""

from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone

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


def cancel_booking(*, user: User, booking_id: int) -> Booking:
    """Atomically cancel an owner's booking before event start and restore seats."""
    with transaction.atomic():
        # Filter by user so another user's booking returns 404 without leaking existence.
        booking = Booking.objects.select_for_update().filter(pk=booking_id, user=user).first()
        if booking is None:
            raise NotFoundError(f"Booking with id {booking_id} was not found.")

        event = Event.objects.select_for_update().get(pk=booking.event_id)

        if booking.status == Booking.Status.CANCELLED:
            raise BadRequestError(
                "Booking is already cancelled.",
                code="already_cancelled",
            )

        if event.has_started:
            raise BadRequestError(
                "Cannot cancel a booking after the event has started.",
                code="event_already_started",
            )

        booking.status = Booking.Status.CANCELLED
        booking.cancelled_at = timezone.now()
        booking.save(update_fields=["status", "cancelled_at"])

        event.seats_available += booking.tickets
        event.save(update_fields=["seats_available", "updated_at"])
        booking.event = event
        return booking
