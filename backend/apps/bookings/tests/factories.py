"""Factory Boy factories for bookings models."""

import factory

from apps.accounts.tests.factories import UserFactory
from apps.bookings.models import Booking
from apps.events.tests.factories import EventFactory


class BookingFactory(factory.django.DjangoModelFactory):
    """Factory creating confirmed bookings with a computed price snapshot."""

    class Meta:
        model = Booking

    user = factory.SubFactory(UserFactory)
    event = factory.SubFactory(EventFactory)
    tickets = 2
    total_price = factory.LazyAttribute(lambda obj: obj.event.ticket_price * obj.tickets)
    status = Booking.Status.CONFIRMED
