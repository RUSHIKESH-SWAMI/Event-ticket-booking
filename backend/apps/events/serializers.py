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


class EventSearchQuerySerializer(serializers.Serializer):
    """Validate optional search/filter query parameters for upcoming events."""

    name = serializers.CharField(required=False, allow_blank=True)
    venue = serializers.CharField(required=False, allow_blank=True)
    category = serializers.ChoiceField(choices=Event.Category.choices, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    min_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
    )
    max_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        min_value=Decimal("0.00"),
        required=False,
    )

    def validate(self, attrs: dict) -> dict:
        """Reject inverted date or price ranges."""
        date_from = attrs.get("date_from")
        date_to = attrs.get("date_to")
        if date_from is not None and date_to is not None and date_from > date_to:
            raise serializers.ValidationError({"date_from": ["date_from cannot be after date_to."]})

        min_price = attrs.get("min_price")
        max_price = attrs.get("max_price")
        if min_price is not None and max_price is not None and min_price > max_price:
            raise serializers.ValidationError(
                {"min_price": ["min_price cannot be greater than max_price."]}
            )

        return attrs


class AddSeatsSerializer(serializers.Serializer):
    """Validate add-seats payload with strict whole-number >= 1."""

    seats = StrictPositiveIntegerField(min_value=1)
