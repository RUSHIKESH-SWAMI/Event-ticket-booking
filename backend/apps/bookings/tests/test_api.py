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


@pytest.mark.django_db
@pytest.mark.parametrize(
    "payload",
    [
        {"tickets": 0},
        {"tickets": -1},
        {"tickets": 2.5},
        {"tickets": 2.0},
        {"tickets": "2"},
        {"tickets": True},
        {"tickets": None},
        {},
    ],
)
def test_book_invalid_ticket_counts_return_400_and_leave_seats_unchanged(
    auth_client: APIClient,
    upcoming_event: Event,
    payload: dict[str, object],
) -> None:
    """Invalid ticket counts return 400 without modifying seats or creating bookings."""
    initial_seats = upcoming_event.seats_available

    response = auth_client.post(
        f"/api/events/{upcoming_event.id}/book",
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"]["code"] == "validation_error"
    upcoming_event.refresh_from_db()
    assert upcoming_event.seats_available == initial_seats
    assert Booking.objects.count() == 0


@pytest.mark.django_db
def test_book_more_than_available_seats_returns_400_and_leaves_unchanged(
    auth_client: APIClient,
) -> None:
    """Requesting seats_available + 1 returns 400 and leaves seats_available intact."""
    event = EventFactory(seats_available=5)

    response = auth_client.post(
        f"/api/events/{event.id}/book",
        {"tickets": 6},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"]["code"] == "insufficient_seats"
    event.refresh_from_db()
    assert event.seats_available == 5
    assert Booking.objects.count() == 0


@pytest.mark.django_db
def test_book_sold_out_event_returns_400(
    auth_client: APIClient,
    sold_out_event: Event,
) -> None:
    """Booking a sold-out event returns 400 and creates no booking."""
    response = auth_client.post(
        f"/api/events/{sold_out_event.id}/book",
        {"tickets": 1},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"]["code"] == "insufficient_seats"
    sold_out_event.refresh_from_db()
    assert sold_out_event.seats_available == 0
    assert Booking.objects.count() == 0


@pytest.mark.django_db
def test_book_past_event_returns_400_and_leaves_unchanged(
    auth_client: APIClient,
    past_event: Event,
) -> None:
    """Booking an event that has already started returns 400 with clear message."""
    initial_seats = past_event.seats_available

    response = auth_client.post(
        f"/api/events/{past_event.id}/book",
        {"tickets": 1},
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "event_already_started"
    assert "started" in body["error"]["message"].lower()
    past_event.refresh_from_db()
    assert past_event.seats_available == initial_seats
    assert Booking.objects.count() == 0


@pytest.mark.django_db
def test_book_nonexistent_event_returns_404(auth_client: APIClient) -> None:
    """Booking a nonexistent event returns 404."""
    response = auth_client.post("/api/events/999999/book", {"tickets": 1}, format="json")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["error"]["code"] == "not_found"
    assert Booking.objects.count() == 0


@pytest.mark.django_db
def test_booking_snapshots_ticket_price_across_future_price_changes(
    auth_client: APIClient,
    admin_client: APIClient,
) -> None:
    """Later ticket_price updates on the event do not alter existing booking total_price."""
    event = EventFactory(ticket_price=Decimal("50.00"), seats_available=20)

    book_resp = auth_client.post(
        f"/api/events/{event.id}/book",
        {"tickets": 2},
        format="json",
    )
    assert book_resp.status_code == status.HTTP_201_CREATED
    booking_id = book_resp.json()["id"]
    assert book_resp.json()["total_price"] == "100.00"

    update_resp = admin_client.put(
        f"/api/events/{event.id}",
        {
            "event_code": event.event_code,
            "name": event.name,
            "venue": event.venue,
            "category": event.category,
            "date_time": event.date_time.isoformat(),
            "ticket_price": "120.00",
            "seats_available": 18,
        },
        format="json",
    )
    assert update_resp.status_code == status.HTTP_200_OK

    booking = Booking.objects.get(id=booking_id)
    assert booking.total_price == Decimal("100.00")
