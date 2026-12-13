"""Factory Boy factories for events models."""

from datetime import timedelta
from decimal import Decimal

import factory
from django.utils import timezone

from apps.events.models import Event


class EventFactory(factory.django.DjangoModelFactory):
    """Factory creating upcoming events with future dates by default."""

    class Meta:
        model = Event

    event_code = factory.Sequence(lambda n: f"EVT-{n:04d}")
    name = factory.Sequence(lambda n: f"Event {n}")
    venue = "Main Hall"
    category = Event.Category.CONCERT
    date_time = factory.LazyFunction(lambda: timezone.now() + timedelta(days=7))
    ticket_price = Decimal("50.00")
    seats_available = 100
