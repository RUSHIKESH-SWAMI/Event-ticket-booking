"""Unit tests for the Event model."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.db import IntegrityError
from django.utils import timezone

from apps.events.models import Event


@pytest.mark.django_db
def test_event_creation_normalizes_event_code() -> None:
    """Saving an Event strips whitespace and uppercases event_code."""
    future_date = timezone.now() + timedelta(days=5)
    event = Event.objects.create(
        event_code="  rock-01 ",
        name="Rock Night",
        venue="City Arena",
        category=Event.Category.CONCERT,
        date_time=future_date,
        ticket_price=Decimal("49.99"),
        seats_available=100,
    )

    assert event.event_code == "ROCK-01"
    assert event.id is not None
    assert event.created_at is not None
    assert event.updated_at is not None
    assert str(event) == "ROCK-01 - Rock Night"


@pytest.mark.django_db
def test_event_code_uniqueness_enforced_at_db_level() -> None:
    """Two events sharing the same normalized event_code violate the DB unique constraint."""
    future_date = timezone.now() + timedelta(days=5)
    Event.objects.create(
        event_code="CONF-2026",
        name="Tech Conf",
        venue="Convention Center",
        category=Event.Category.CONFERENCE,
        date_time=future_date,
        ticket_price=Decimal("100.00"),
        seats_available=50,
    )

    with pytest.raises(IntegrityError):
        Event.objects.create(
            event_code="  conf-2026 ",
            name="Another Conf",
            venue="Hall B",
            category=Event.Category.CONFERENCE,
            date_time=future_date,
            ticket_price=Decimal("20.00"),
            seats_available=10,
        )


@pytest.mark.django_db
def test_event_has_started_and_is_sold_out_properties() -> None:
    """has_started reflects past/now date_time and is_sold_out reflects 0 seats."""
    now = timezone.now()
    past_event = Event.objects.create(
        event_code="PAST-01",
        name="Past Play",
        venue="Old Theatre",
        category=Event.Category.THEATRE,
        date_time=now - timedelta(hours=1),
        ticket_price=Decimal("25.00"),
        seats_available=0,
    )
    upcoming_event = Event.objects.create(
        event_code="FUT-01",
        name="Future Match",
        venue="Stadium",
        category=Event.Category.SPORTS,
        date_time=now + timedelta(days=2),
        ticket_price=Decimal("15.00"),
        seats_available=20,
    )

    assert past_event.has_started is True
    assert past_event.is_sold_out is True
    assert upcoming_event.has_started is False
    assert upcoming_event.is_sold_out is False


@pytest.mark.django_db
def test_event_default_ordering_is_date_time_ascending() -> None:
    """Default Event queryset orders events by date_time ascending."""
    now = timezone.now()
    later = Event.objects.create(
        event_code="EVT-LATER",
        name="Later Event",
        venue="Arena",
        category=Event.Category.CONCERT,
        date_time=now + timedelta(days=10),
        ticket_price=Decimal("10.00"),
        seats_available=10,
    )
    sooner = Event.objects.create(
        event_code="EVT-SOONER",
        name="Sooner Event",
        venue="Arena",
        category=Event.Category.CONCERT,
        date_time=now + timedelta(days=2),
        ticket_price=Decimal("10.00"),
        seats_available=10,
    )

    assert list(Event.objects.values_list("id", flat=True)) == [sooner.id, later.id]
