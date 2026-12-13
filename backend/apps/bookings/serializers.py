"""Serializers for the bookings app."""

from rest_framework import serializers

from apps.bookings.models import Booking
from apps.common.fields import StrictPositiveIntegerField
from apps.events.models import Event


class BookEventInputSerializer(serializers.Serializer):
    """Validate ticket count for booking requests."""

    tickets = StrictPositiveIntegerField(min_value=1)


class EventSummarySerializer(serializers.ModelSerializer):
    """Compact event details embedded in booking responses."""

    class Meta:
        model = Event
        fields = (
            "id",
            "event_code",
            "name",
            "venue",
            "category",
            "date_time",
            "ticket_price",
        )
        read_only_fields = fields


class BookingSerializer(serializers.ModelSerializer):
    """Read representation of a booking including event summary and cancellability."""

    event = EventSummarySerializer(read_only=True)
    can_cancel = serializers.BooleanField(read_only=True)

    class Meta:
        model = Booking
        fields = (
            "id",
            "event",
            "tickets",
            "total_price",
            "status",
            "booked_at",
            "cancelled_at",
            "can_cancel",
        )
        read_only_fields = fields
