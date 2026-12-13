"""Service-level and concurrency tests for bookings."""

from threading import Barrier, Thread

import pytest
from django.db import connections

from apps.accounts.tests.factories import UserFactory
from apps.bookings.models import Booking
from apps.bookings.services import book_tickets
from apps.common.exceptions import BadRequestError
from apps.events.tests.factories import EventFactory


@pytest.mark.django_db(transaction=True)
def test_concurrent_bookings_for_last_seat_cannot_oversell() -> None:
    """Two simultaneous bookings for the final seat serialize via select_for_update."""
    event = EventFactory(seats_available=1)
    user_one = UserFactory()
    user_two = UserFactory()

    barrier = Barrier(2)
    results: list[str] = []

    def attempt_booking(user_obj) -> None:
        try:
            barrier.wait(timeout=5)
            book_tickets(user=user_obj, event_id=event.id, tickets=1)
            results.append("ok")
        except BadRequestError:
            results.append("rejected")
        finally:
            connections.close_all()

    t1 = Thread(target=attempt_booking, args=(user_one,))
    t2 = Thread(target=attempt_booking, args=(user_two,))
    t1.start()
    t2.start()
    t1.join(timeout=10)
    t2.join(timeout=10)

    event.refresh_from_db()
    assert sorted(results) == ["ok", "rejected"]
    assert event.seats_available == 0
    assert Booking.objects.filter(event=event, status=Booking.Status.CONFIRMED).count() == 1
