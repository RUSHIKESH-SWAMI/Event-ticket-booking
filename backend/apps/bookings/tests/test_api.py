"""API integration tests for bookings endpoints."""

from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APIClient

from apps.accounts.tests.factories import UserFactory
from apps.bookings.models import Booking
from apps.bookings.tests.factories import BookingFactory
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


@pytest.mark.django_db
def test_my_bookings_returns_own_bookings_newest_first_with_can_cancel(
    auth_client: APIClient,
    user: User,
    upcoming_event: Event,
    past_event: Event,
) -> None:
    """GET /api/bookings/me returns only own bookings ordered newest first."""
    other_user = UserFactory()
    BookingFactory(user=other_user, event=upcoming_event)

    older = BookingFactory(user=user, event=past_event, status=Booking.Status.CONFIRMED)
    cancelled = BookingFactory(user=user, event=upcoming_event, status=Booking.Status.CANCELLED)
    newest = BookingFactory(user=user, event=upcoming_event, status=Booking.Status.CONFIRMED)

    response = auth_client.get("/api/bookings/me")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert [item["id"] for item in body] == [newest.id, cancelled.id, older.id]

    assert body[0]["can_cancel"] is True
    assert body[0]["event"]["name"] == upcoming_event.name
    assert body[0]["event"]["venue"] == upcoming_event.venue
    assert "date_time" in body[0]["event"]
    assert body[1]["can_cancel"] is False
    assert body[2]["can_cancel"] is False


@pytest.mark.django_db
def test_my_bookings_returns_empty_list_when_user_has_none(auth_client: APIClient) -> None:
    """GET /api/bookings/me returns [] for a user with no bookings."""
    response = auth_client.get("/api/bookings/me")

    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []


@pytest.mark.django_db
def test_my_bookings_requires_authentication(api_client: APIClient) -> None:
    """Unauthenticated GET /api/bookings/me returns 401."""
    response = api_client.get("/api/bookings/me")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.django_db
def test_cancel_booking_owner_returns_200_and_restores_seats(
    auth_client: APIClient,
    user: User,
) -> None:
    """POST /api/bookings/:id/cancel marks booking cancelled and returns seats."""
    event = EventFactory(seats_available=10)
    booking = BookingFactory(user=user, event=event, tickets=4)

    response = auth_client.post(f"/api/bookings/{booking.id}/cancel")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["status"] == Booking.Status.CANCELLED
    assert body["cancelled_at"] is not None
    assert body["can_cancel"] is False

    booking.refresh_from_db()
    event.refresh_from_db()
    assert booking.status == Booking.Status.CANCELLED
    assert booking.cancelled_at is not None
    assert event.seats_available == 14


@pytest.mark.django_db
def test_cancel_booking_twice_returns_400_without_double_refunding_seats(
    auth_client: APIClient,
    user: User,
) -> None:
    """Cancelling an already-cancelled booking returns 400 and does not add seats again."""
    event = EventFactory(seats_available=10)
    booking = BookingFactory(user=user, event=event, tickets=3)

    first = auth_client.post(f"/api/bookings/{booking.id}/cancel")
    assert first.status_code == status.HTTP_200_OK

    second = auth_client.post(f"/api/bookings/{booking.id}/cancel")
    assert second.status_code == status.HTTP_400_BAD_REQUEST
    assert second.json()["error"]["code"] == "already_cancelled"

    event.refresh_from_db()
    assert event.seats_available == 13


@pytest.mark.django_db
def test_cancel_other_users_booking_returns_404_and_leaves_unchanged(
    auth_client: APIClient,
) -> None:
    """Cancelling another user's booking returns 404 to avoid revealing its existence."""
    other_user = UserFactory()
    event = EventFactory(seats_available=10)
    booking = BookingFactory(user=other_user, event=event, tickets=2)

    response = auth_client.post(f"/api/bookings/{booking.id}/cancel")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["error"]["code"] == "not_found"
    booking.refresh_from_db()
    event.refresh_from_db()
    assert booking.status == Booking.Status.CONFIRMED
    assert event.seats_available == 10


@pytest.mark.django_db
def test_cancel_booking_after_event_started_returns_400_and_leaves_unchanged(
    auth_client: APIClient,
    user: User,
    past_event: Event,
) -> None:
    """Cannot cancel a booking once the event has started."""
    initial_seats = past_event.seats_available
    booking = BookingFactory(user=user, event=past_event, tickets=2)

    response = auth_client.post(f"/api/bookings/{booking.id}/cancel")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"]["code"] == "event_already_started"
    booking.refresh_from_db()
    past_event.refresh_from_db()
    assert booking.status == Booking.Status.CONFIRMED
    assert past_event.seats_available == initial_seats


@pytest.mark.django_db
def test_cancel_nonexistent_booking_returns_404(auth_client: APIClient) -> None:
    """Cancelling a nonexistent booking returns 404."""
    response = auth_client.post("/api/bookings/999999/cancel")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.django_db
def test_cancel_booking_requires_authentication(
    api_client: APIClient,
    user: User,
    upcoming_event: Event,
) -> None:
    """Unauthenticated POST /api/bookings/:id/cancel returns 401."""
    booking = BookingFactory(user=user, event=upcoming_event)

    response = api_client.post(f"/api/bookings/{booking.id}/cancel")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"
