"""API integration tests for bookings endpoints."""

from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.bookings.models import Booking
from apps.events.models import Event
from apps.events.tests.factories import EventFactory

User = get_user_model()


@pytest.mark.django_db
def test_book_tickets_happy_path_returns_201_and_decrements_seats(
    auth_client: APIClient,
    user: User,
) -> None:
    """POST /api/events/:id/book creates CONFIRMED booking and decrements seats."""
    event = EventFactory(ticket_price=Decimal("45.00"), seats_available=10)

    response = auth_client.post(
        f"/api/events/{event.id}/book",
        {"tickets": 3},
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["tickets"] == 3
    assert body["total_price"] == "135.00"
    assert body["status"] == Booking.Status.CONFIRMED
    assert body["booked_at"] is not None
    assert body["can_cancel"] is True
    assert body["event"]["id"] == event.id
    assert body["event"]["name"] == event.name
    assert body["event"]["venue"] == event.venue

    event.refresh_from_db()
    assert event.seats_available == 7
    assert event.is_sold_out is False

    booking = Booking.objects.get(id=body["id"])
    assert booking.user_id == user.id
    assert booking.event_id == event.id
    assert booking.tickets == 3
    assert booking.total_price == Decimal("135.00")


@pytest.mark.django_db
def test_book_all_remaining_seats_marks_event_sold_out(auth_client: APIClient) -> None:
    """Booking the exact remaining seat count succeeds and marks event sold out."""
    event = EventFactory(ticket_price=Decimal("20.00"), seats_available=4)

    response = auth_client.post(
        f"/api/events/{event.id}/book",
        {"tickets": 4},
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    event.refresh_from_db()
    assert event.seats_available == 0
    assert event.is_sold_out is True


@pytest.mark.django_db
def test_book_tickets_requires_authentication(
    api_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Unauthenticated POST /api/events/:id/book returns 401."""
    response = api_client.post(
        f"/api/events/{upcoming_event.id}/book",
        {"tickets": 1},
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"
    assert Booking.objects.count() == 0
