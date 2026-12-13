"""Unit tests for the Booking model."""

from decimal import Decimal

import pytest
from django.db.models import ProtectedError

from apps.accounts.tests.factories import UserFactory
from apps.bookings.models import Booking
from apps.events.models import Event


@pytest.mark.django_db
def test_booking_creation_defaults_and_total_price(upcoming_event: Event) -> None:
    """Booking defaults to CONFIRMED, stores total_price, and sets booked_at."""
    user = UserFactory()
    booking = Booking.objects.create(
        user=user,
        event=upcoming_event,
        tickets=3,
        total_price=upcoming_event.ticket_price * 3,
    )

    assert booking.id is not None
    assert booking.status == Booking.Status.CONFIRMED
    assert booking.cancelled_at is None
    assert booking.booked_at is not None
    assert booking.total_price == Decimal("150.00")
    assert booking.can_cancel is True


@pytest.mark.django_db
def test_booking_can_cancel_false_when_cancelled_or_event_started(
    upcoming_event: Event,
    past_event: Event,
) -> None:
    """can_cancel is False for cancelled bookings or already-started events."""
    user = UserFactory()
    cancelled = Booking.objects.create(
        user=user,
        event=upcoming_event,
        tickets=1,
        total_price=upcoming_event.ticket_price,
        status=Booking.Status.CANCELLED,
    )
    past_booking = Booking.objects.create(
        user=user,
        event=past_event,
        tickets=1,
        total_price=past_event.ticket_price,
    )

    assert cancelled.can_cancel is False
    assert past_booking.can_cancel is False


@pytest.mark.django_db
def test_booking_protects_event_from_direct_deletion(upcoming_event: Event) -> None:
    """Event FK uses on_delete=PROTECT so referenced events cannot be deleted directly."""
    user = UserFactory()
    Booking.objects.create(
        user=user,
        event=upcoming_event,
        tickets=1,
        total_price=upcoming_event.ticket_price,
    )

    with pytest.raises(ProtectedError):
        upcoming_event.delete()
