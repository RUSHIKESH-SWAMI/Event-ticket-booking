"""API integration tests for events endpoints."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APIClient

from apps.bookings.models import Booking
from apps.bookings.tests.factories import BookingFactory
from apps.events.models import Event
from apps.events.tests.factories import EventFactory

EVENTS_URL = "/api/events"
EVENTS_SEARCH_URL = "/api/events/search"


def _valid_event_payload(**overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "event_code": "  rock-2026 ",
        "name": "Summer Rock Fest",
        "venue": "Grand Arena",
        "category": Event.Category.CONCERT,
        "date_time": (timezone.now() + timedelta(days=10)).isoformat(),
        "ticket_price": "75.50",
        "seats_available": 250,
    }
    payload.update(overrides)
    return payload


@pytest.mark.django_db
def test_create_event_as_admin_returns_201_and_persists(admin_client: APIClient) -> None:
    """POST /api/events by admin creates event, normalizes code, and returns 201."""
    payload = _valid_event_payload()

    response = admin_client.post(EVENTS_URL, payload, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["event_code"] == "ROCK-2026"
    assert body["name"] == "Summer Rock Fest"
    assert body["venue"] == "Grand Arena"
    assert body["category"] == Event.Category.CONCERT
    assert body["ticket_price"] == "75.50"
    assert body["seats_available"] == 250
    assert body["has_started"] is False
    assert body["is_sold_out"] is False

    created = Event.objects.get(id=body["id"])
    assert created.event_code == "ROCK-2026"
    assert created.seats_available == 250


@pytest.mark.django_db
def test_create_free_event_allowed(admin_client: APIClient) -> None:
    """Free events with ticket_price 0.00 are allowed."""
    response = admin_client.post(
        EVENTS_URL,
        _valid_event_payload(event_code="FREE-01", ticket_price="0.00", seats_available=0),
        format="json",
    )

    assert response.status_code == status.HTTP_201_CREATED
    body = response.json()
    assert body["ticket_price"] == "0.00"
    assert body["is_sold_out"] is True


@pytest.mark.django_db
def test_create_event_as_normal_user_returns_403(auth_client: APIClient) -> None:
    """Regular users cannot create events and receive 403."""
    response = auth_client.post(EVENTS_URL, _valid_event_payload(), format="json")

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["error"]["code"] == "permission_denied"
    assert Event.objects.count() == 0


@pytest.mark.django_db
def test_create_event_without_token_returns_401(api_client: APIClient) -> None:
    """Unauthenticated POST /api/events returns 401."""
    response = api_client.post(EVENTS_URL, _valid_event_payload(), format="json")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"
    assert Event.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize(
    ("overrides", "expected_field"),
    [
        ({"event_code": ""}, "event_code"),
        ({"event_code": "   "}, "event_code"),
        ({"name": ""}, "name"),
        ({"name": "   "}, "name"),
        ({"venue": ""}, "venue"),
        ({"venue": "   "}, "venue"),
        ({"category": "festival"}, "category"),
        ({"ticket_price": "-5.00"}, "ticket_price"),
        ({"seats_available": -1}, "seats_available"),
        ({"seats_available": 2.5}, "seats_available"),
        ({"seats_available": 2.0}, "seats_available"),
        ({"seats_available": "10"}, "seats_available"),
        ({"seats_available": True}, "seats_available"),
        ({"seats_available": None}, "seats_available"),
    ],
)
def test_create_event_invalid_fields_return_400(
    admin_client: APIClient,
    overrides: dict[str, object],
    expected_field: str,
) -> None:
    """Invalid or blank event fields return 400 validation_error."""
    response = admin_client.post(
        EVENTS_URL,
        _valid_event_payload(**overrides),
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert expected_field in body["error"]["details"]
    assert Event.objects.count() == 0


@pytest.mark.django_db
def test_create_event_missing_required_fields_returns_400(admin_client: APIClient) -> None:
    """Missing required fields return 400 validation_error."""
    response = admin_client.post(EVENTS_URL, {}, format="json")

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    for field in ("event_code", "name", "venue", "category", "date_time", "ticket_price"):
        assert field in body["error"]["details"]


@pytest.mark.django_db
def test_create_event_with_past_date_returns_400(admin_client: APIClient) -> None:
    """Creating an event in the past is rejected with 400."""
    past = (timezone.now() - timedelta(minutes=5)).isoformat()
    response = admin_client.post(
        EVENTS_URL,
        _valid_event_payload(date_time=past),
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert "date_time" in body["error"]["details"]
    assert "future" in body["error"]["details"]["date_time"][0].lower()
    assert Event.objects.count() == 0


@pytest.mark.django_db
@pytest.mark.parametrize("incoming_code", ["ABC1", "  abc1 "])
def test_create_event_duplicate_code_returns_409(
    admin_client: APIClient,
    incoming_code: str,
) -> None:
    """Creating an event with an existing normalized code is rejected with 409."""
    EventFactory(event_code="ABC1")

    response = admin_client.post(
        EVENTS_URL,
        _valid_event_payload(event_code=incoming_code),
        format="json",
    )

    assert response.status_code == status.HTTP_409_CONFLICT
    body = response.json()
    assert body["error"]["code"] == "duplicate_event_code"
    assert "event_code" in body["error"]["details"]
    assert Event.objects.count() == 1


@pytest.mark.django_db
def test_list_upcoming_events_excludes_past_and_orders_ascending(
    auth_client: APIClient,
    past_event: Event,
    sold_out_event: Event,
) -> None:
    """GET /api/events returns only future events sorted by date_time asc for logged-in users."""
    now = timezone.now()
    later = EventFactory(date_time=now + timedelta(days=20), event_code="LATER-01")
    sooner = EventFactory(date_time=now + timedelta(days=2), event_code="SOON-01")

    response = auth_client.get(EVENTS_URL)

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    returned_ids = [item["id"] for item in body]
    assert past_event.id not in returned_ids
    assert returned_ids == [sooner.id, sold_out_event.id, later.id]

    sold_out_item = next(item for item in body if item["id"] == sold_out_event.id)
    assert sold_out_item["has_started"] is False
    assert sold_out_item["is_sold_out"] is True

    sooner_item = body[0]
    assert sooner_item["has_started"] is False
    assert sooner_item["is_sold_out"] is False


@pytest.mark.django_db
def test_list_events_requires_authentication(api_client: APIClient) -> None:
    """Unauthenticated GET /api/events returns 401."""
    response = api_client.get(EVENTS_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.django_db
def test_retrieve_event_returns_200_for_authenticated_user(
    auth_client: APIClient,
    upcoming_event: Event,
) -> None:
    """GET /api/events/:id returns event details for any authenticated user."""
    response = auth_client.get(f"{EVENTS_URL}/{upcoming_event.id}")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["id"] == upcoming_event.id
    assert body["event_code"] == upcoming_event.event_code
    assert body["name"] == upcoming_event.name
    assert body["has_started"] is False
    assert body["is_sold_out"] is False


@pytest.mark.django_db
def test_retrieve_missing_event_returns_404(auth_client: APIClient) -> None:
    """GET /api/events/:id for nonexistent id returns 404 in standard error format."""
    response = auth_client.get(f"{EVENTS_URL}/999999")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.django_db
def test_retrieve_event_requires_authentication(
    api_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Unauthenticated GET /api/events/:id returns 401."""
    response = api_client.get(f"{EVENTS_URL}/{upcoming_event.id}")

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.django_db
def test_update_event_as_admin_saves_changes(
    admin_client: APIClient,
    upcoming_event: Event,
) -> None:
    """PUT /api/events/:id by admin updates fields and returns 200."""
    payload = _valid_event_payload(
        event_code="updated-01",
        name="Updated Gala",
        venue="New Stadium",
        category=Event.Category.SPORTS,
        ticket_price="120.00",
        seats_available=500,
    )

    response = admin_client.put(f"{EVENTS_URL}/{upcoming_event.id}", payload, format="json")

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["event_code"] == "UPDATED-01"
    assert body["name"] == "Updated Gala"
    assert body["seats_available"] == 500

    upcoming_event.refresh_from_db()
    assert upcoming_event.event_code == "UPDATED-01"
    assert upcoming_event.name == "Updated Gala"
    assert upcoming_event.venue == "New Stadium"
    assert upcoming_event.seats_available == 500


@pytest.mark.django_db
def test_update_event_keeping_own_code_is_allowed(
    admin_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Updating an event while keeping its own code (any casing) succeeds."""
    payload = _valid_event_payload(
        event_code=upcoming_event.event_code.lower(),
        name="Renamed Event",
    )

    response = admin_client.put(f"{EVENTS_URL}/{upcoming_event.id}", payload, format="json")

    assert response.status_code == status.HTTP_200_OK
    upcoming_event.refresh_from_db()
    assert upcoming_event.name == "Renamed Event"
    assert upcoming_event.event_code == upcoming_event.event_code


@pytest.mark.django_db
def test_update_event_to_other_events_code_returns_409_and_leaves_unchanged(
    admin_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Updating event_code to another event's code is rejected and leaves DB untouched."""
    other = EventFactory(event_code="TAKEN-99")
    original_code = upcoming_event.event_code
    original_name = upcoming_event.name

    response = admin_client.put(
        f"{EVENTS_URL}/{upcoming_event.id}",
        _valid_event_payload(event_code=f" {other.event_code.lower()} ", name="Should Not Save"),
        format="json",
    )

    assert response.status_code == status.HTTP_409_CONFLICT
    assert response.json()["error"]["code"] == "duplicate_event_code"
    upcoming_event.refresh_from_db()
    assert upcoming_event.event_code == original_code
    assert upcoming_event.name == original_name


@pytest.mark.django_db
def test_update_event_as_normal_user_returns_403(
    auth_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Normal users cannot update events and leave DB unchanged."""
    original_name = upcoming_event.name

    response = auth_client.put(
        f"{EVENTS_URL}/{upcoming_event.id}",
        _valid_event_payload(name="Hijacked"),
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["error"]["code"] == "permission_denied"
    upcoming_event.refresh_from_db()
    assert upcoming_event.name == original_name


@pytest.mark.django_db
def test_update_missing_event_returns_404(admin_client: APIClient) -> None:
    """PUT /api/events/:id for missing event returns 404."""
    response = admin_client.put(f"{EVENTS_URL}/999999", _valid_event_payload(), format="json")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.django_db
def test_update_event_validates_past_date_and_invalid_fields(
    admin_client: APIClient,
    upcoming_event: Event,
) -> None:
    """PUT /api/events/:id applies the same field and future-date validations as create."""
    past = (timezone.now() - timedelta(hours=1)).isoformat()

    response = admin_client.put(
        f"{EVENTS_URL}/{upcoming_event.id}",
        _valid_event_payload(date_time=past),
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"]["code"] == "validation_error"
    assert "date_time" in response.json()["error"]["details"]


@pytest.mark.django_db
def test_delete_event_as_admin_removes_event(
    admin_client: APIClient,
    upcoming_event: Event,
) -> None:
    """DELETE /api/events/:id by admin deletes the event and returns 204."""
    response = admin_client.delete(f"{EVENTS_URL}/{upcoming_event.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert Event.objects.filter(id=upcoming_event.id).exists() is False


@pytest.mark.django_db
def test_delete_event_as_normal_user_returns_403_and_keeps_event(
    auth_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Normal users cannot delete events and leave DB untouched."""
    response = auth_client.delete(f"{EVENTS_URL}/{upcoming_event.id}")

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["error"]["code"] == "permission_denied"
    assert Event.objects.filter(id=upcoming_event.id).exists() is True


@pytest.mark.django_db
def test_delete_missing_event_returns_404(admin_client: APIClient) -> None:
    """DELETE /api/events/:id for missing event returns 404."""
    response = admin_client.delete(f"{EVENTS_URL}/999999")

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.django_db
def test_search_events_individual_and_combined_filters(
    auth_client: APIClient,
    past_event: Event,
) -> None:
    """GET /api/events/search supports each filter individually, combined, and excludes past."""
    now = timezone.now()
    # Make sure past_event shares a searchable word to prove past events never appear.
    past_event.name = "Rock Past Concert"
    past_event.save()

    rock_day5 = EventFactory(
        event_code="SRC-1",
        name="Indie Rock Festival",
        venue="Madison Square Garden",
        category=Event.Category.CONCERT,
        date_time=now + timedelta(days=5),
        ticket_price=Decimal("50.00"),
    )
    jazz_day10 = EventFactory(
        event_code="SRC-2",
        name="Midnight Jazz Gala",
        venue="Blue Note Club",
        category=Event.Category.CONCERT,
        date_time=now + timedelta(days=10),
        ticket_price=Decimal("100.00"),
    )
    tech_day15 = EventFactory(
        event_code="SRC-3",
        name="PyCon Summit",
        venue="Metro Convention Hall",
        category=Event.Category.CONFERENCE,
        date_time=now + timedelta(days=15),
        ticket_price=Decimal("150.00"),
    )

    # 1. No filters -> all upcoming ordered ascending, excluding past
    no_filter = auth_client.get(EVENTS_SEARCH_URL)
    assert no_filter.status_code == status.HTTP_200_OK
    assert [e["id"] for e in no_filter.json()] == [rock_day5.id, jazz_day10.id, tech_day15.id]

    # 2. name partial + case-insensitive (also proves past_event is excluded)
    by_name = auth_client.get(EVENTS_SEARCH_URL, {"name": "rock"})
    assert by_name.status_code == status.HTTP_200_OK
    assert [e["id"] for e in by_name.json()] == [rock_day5.id]

    # 3. venue partial + case-insensitive
    by_venue = auth_client.get(EVENTS_SEARCH_URL, {"venue": "blue note"})
    assert by_venue.status_code == status.HTTP_200_OK
    assert [e["id"] for e in by_venue.json()] == [jazz_day10.id]

    # 4. category exact choice
    by_cat = auth_client.get(EVENTS_SEARCH_URL, {"category": Event.Category.CONFERENCE})
    assert by_cat.status_code == status.HTTP_200_OK
    assert [e["id"] for e in by_cat.json()] == [tech_day15.id]

    # 5. date_from & date_to inclusive boundaries
    d5 = (now + timedelta(days=5)).date().isoformat()
    d10 = (now + timedelta(days=10)).date().isoformat()
    by_date_from = auth_client.get(EVENTS_SEARCH_URL, {"date_from": d10})
    assert [e["id"] for e in by_date_from.json()] == [jazz_day10.id, tech_day15.id]

    by_date_to = auth_client.get(EVENTS_SEARCH_URL, {"date_to": d5})
    assert [e["id"] for e in by_date_to.json()] == [rock_day5.id]

    by_date_range = auth_client.get(EVENTS_SEARCH_URL, {"date_from": d5, "date_to": d10})
    assert [e["id"] for e in by_date_range.json()] == [rock_day5.id, jazz_day10.id]

    # 6. min_price & max_price inclusive boundaries
    by_min_price = auth_client.get(EVENTS_SEARCH_URL, {"min_price": "100.00"})
    assert [e["id"] for e in by_min_price.json()] == [jazz_day10.id, tech_day15.id]

    by_max_price = auth_client.get(EVENTS_SEARCH_URL, {"max_price": "50.00"})
    assert [e["id"] for e in by_max_price.json()] == [rock_day5.id]

    by_price_range = auth_client.get(
        EVENTS_SEARCH_URL, {"min_price": "50.00", "max_price": "100.00"}
    )
    assert [e["id"] for e in by_price_range.json()] == [rock_day5.id, jazz_day10.id]

    # 7. combined filters (AND)
    combined = auth_client.get(
        EVENTS_SEARCH_URL,
        {
            "category": Event.Category.CONCERT,
            "venue": "square",
            "min_price": "40",
            "max_price": "60",
        },
    )
    assert combined.status_code == status.HTTP_200_OK
    assert [e["id"] for e in combined.json()] == [rock_day5.id]


@pytest.mark.django_db
@pytest.mark.parametrize(
    "query_params",
    [
        {"date_from": "not-a-date"},
        {"date_to": "2026-99-99"},
        {"min_price": "abc"},
        {"max_price": "-10"},
        {"category": "invalid_category"},
        {"date_from": "2026-12-20", "date_to": "2026-12-10"},
        {"min_price": "100", "max_price": "50"},
    ],
)
def test_search_events_invalid_query_params_return_400(
    auth_client: APIClient,
    query_params: dict[str, str],
) -> None:
    """Invalid search query parameters or inverted ranges return 400 validation_error."""
    response = auth_client.get(EVENTS_SEARCH_URL, query_params)

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["error"]["code"] == "validation_error"


@pytest.mark.django_db
def test_search_events_requires_authentication(api_client: APIClient) -> None:
    """Unauthenticated GET /api/events/search returns 401."""
    response = api_client.get(EVENTS_SEARCH_URL)

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.django_db
def test_add_seats_as_admin_increments_seats_atomically(
    admin_client: APIClient,
    sold_out_event: Event,
) -> None:
    """POST /api/events/:id/add-seats by admin increments seats_available by exact count."""
    initial_seats = sold_out_event.seats_available

    response = admin_client.post(
        f"{EVENTS_URL}/{sold_out_event.id}/add-seats",
        {"seats": 50},
        format="json",
    )

    assert response.status_code == status.HTTP_200_OK
    body = response.json()
    assert body["seats_available"] == initial_seats + 50
    assert body["is_sold_out"] is False

    sold_out_event.refresh_from_db()
    assert sold_out_event.seats_available == initial_seats + 50


@pytest.mark.django_db
def test_add_seats_as_normal_user_returns_403_and_leaves_unchanged(
    auth_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Normal users cannot add seats and leave seats_available unchanged."""
    initial_seats = upcoming_event.seats_available

    response = auth_client.post(
        f"{EVENTS_URL}/{upcoming_event.id}/add-seats",
        {"seats": 10},
        format="json",
    )

    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert response.json()["error"]["code"] == "permission_denied"
    upcoming_event.refresh_from_db()
    assert upcoming_event.seats_available == initial_seats


@pytest.mark.django_db
def test_add_seats_missing_event_returns_404(admin_client: APIClient) -> None:
    """POST /api/events/:id/add-seats for nonexistent event returns 404."""
    response = admin_client.post(
        f"{EVENTS_URL}/999999/add-seats",
        {"seats": 10},
        format="json",
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND
    assert response.json()["error"]["code"] == "not_found"


@pytest.mark.django_db
def test_add_seats_without_token_returns_401(
    api_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Unauthenticated POST /api/events/:id/add-seats returns 401."""
    response = api_client.post(
        f"{EVENTS_URL}/{upcoming_event.id}/add-seats",
        {"seats": 10},
        format="json",
    )

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["error"]["code"] == "not_authenticated"


@pytest.mark.django_db
@pytest.mark.parametrize(
    "payload",
    [
        {"seats": 0},
        {"seats": -5},
        {"seats": 2.5},
        {"seats": 2.0},
        {"seats": "10"},
        {"seats": True},
        {"seats": None},
        {},
    ],
)
def test_add_seats_invalid_values_return_400_and_leave_unchanged(
    admin_client: APIClient,
    upcoming_event: Event,
    payload: dict[str, object],
) -> None:
    """Invalid seat payloads return 400 and never modify seats_available in DB."""
    initial_seats = upcoming_event.seats_available

    response = admin_client.post(
        f"{EVENTS_URL}/{upcoming_event.id}/add-seats",
        payload,
        format="json",
    )

    assert response.status_code == status.HTTP_400_BAD_REQUEST
    body = response.json()
    assert body["error"]["code"] == "validation_error"
    assert "seats" in body["error"]["details"]

    upcoming_event.refresh_from_db()
    assert upcoming_event.seats_available == initial_seats


@pytest.mark.django_db
def test_delete_event_with_confirmed_booking_returns_409_and_keeps_event(
    admin_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Deleting an event that has confirmed bookings returns 409 and keeps the event."""
    BookingFactory(event=upcoming_event, status=Booking.Status.CONFIRMED)

    response = admin_client.delete(f"{EVENTS_URL}/{upcoming_event.id}")

    assert response.status_code == status.HTTP_409_CONFLICT
    body = response.json()
    assert body["error"]["code"] == "event_has_active_bookings"
    assert "active bookings" in body["error"]["message"].lower()
    assert Event.objects.filter(id=upcoming_event.id).exists() is True


@pytest.mark.django_db
def test_delete_event_with_only_cancelled_bookings_returns_204(
    admin_client: APIClient,
    upcoming_event: Event,
) -> None:
    """Events with only cancelled bookings can be deleted (removing cancelled bookings)."""
    cancelled = BookingFactory(event=upcoming_event, status=Booking.Status.CANCELLED)

    response = admin_client.delete(f"{EVENTS_URL}/{upcoming_event.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT
    assert Event.objects.filter(id=upcoming_event.id).exists() is False
    assert Booking.objects.filter(id=cancelled.id).exists() is False
