"""Reusable DRF serializer fields shared across apps."""

from typing import Any

from rest_framework import serializers


class StrictPositiveIntegerField(serializers.Field):
    """Whole-number integer field rejecting floats (even 2.0), strings, booleans, and null."""

    def __init__(self, *, min_value: int = 1, **kwargs: Any) -> None:
        self.min_value = min_value
        super().__init__(**kwargs)

    def to_internal_value(self, data: Any) -> int:
        """Accept only native Python ints (excluding bool) >= min_value."""
        # In Python, bool subclasses int, so explicitly exclude booleans first.
        if isinstance(data, bool) or not isinstance(data, int):
            raise serializers.ValidationError("A valid whole integer is required.")
        if data < self.min_value:
            raise serializers.ValidationError(
                f"Ensure this value is greater than or equal to {self.min_value}."
            )
        return data

    def to_representation(self, value: int) -> int:
        """Return integer representation directly."""
        return int(value)
