"""Serializers for the events app."""

from decimal import Decimal

from django.utils import timezone
from rest_framework import serializers

from apps.common.fields import StrictPositiveIntegerField
from apps.events.models import Event


class EventSerializer(serializers.ModelSerializer):
    """Read representation of an event including computed availability flags."""

    has_started = serializers.BooleanField(read_only=True)
    is_sold_out = serializers.BooleanField(read_only=True)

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
            "seats_available",
            "has_started",
            "is_sold_out",
            "created_at",
            "updated_at",
        )
        read_only_fields = fields


class EventInputSerializer(serializers.Serializer):
    """Validate event creation and full-update request bodies."""

    event_code = serializers.CharField(max_length=50, trim_whitespace=True)
    name = serializers.CharField(max_length=255, trim_whitespace=True)
    venue = serializers.CharField(max_length=255, trim_whitespace=True)
    category = serializers.ChoiceField(choices=Event.Category.choices)
    date_time = serializers.DateTimeField()
    ticket_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.00"),
    )
    seats_available = StrictPositiveIntegerField(min_value=0)

    def validate_date_time(self, value):
        """Ensure event start time is strictly in the future."""
        if value <= timezone.now():
            raise serializers.ValidationError("Event date must be in the future.")
        return value
