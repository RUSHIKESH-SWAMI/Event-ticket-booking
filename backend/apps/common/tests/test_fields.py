"""Unit tests for StrictPositiveIntegerField."""

import pytest
from rest_framework import serializers

from apps.common.fields import StrictPositiveIntegerField


class _MinOneSerializer(serializers.Serializer):
    value = StrictPositiveIntegerField(min_value=1)


class _MinZeroSerializer(serializers.Serializer):
    value = StrictPositiveIntegerField(min_value=0)


@pytest.mark.parametrize("valid_value", [1, 50])
def test_strict_int_field_accepts_positive_integers(valid_value: int) -> None:
    """StrictPositiveIntegerField accepts valid whole integers >= min_value."""
    serializer = _MinOneSerializer(data={"value": valid_value})

    assert serializer.is_valid() is True
    assert serializer.validated_data["value"] == valid_value


def test_strict_int_field_allows_zero_when_min_value_is_zero() -> None:
    """StrictPositiveIntegerField accepts 0 when configured with min_value=0."""
    serializer = _MinZeroSerializer(data={"value": 0})

    assert serializer.is_valid() is True
    assert serializer.validated_data["value"] == 0


@pytest.mark.parametrize(
    "invalid_value",
    [
        0,
        -1,
        2.5,
        2.0,
        "2",
        True,
        False,
        None,
    ],
)
def test_strict_int_field_rejects_non_strict_or_below_min_values(invalid_value: object) -> None:
    """Reject 0 (when min=1), negatives, floats (even 2.0), strings, booleans, and null."""
    serializer = _MinOneSerializer(data={"value": invalid_value})

    assert serializer.is_valid() is False
    assert "value" in serializer.errors


def test_strict_int_field_rejects_missing_value() -> None:
    """Reject payload when field is omitted."""
    serializer = _MinOneSerializer(data={})

    assert serializer.is_valid() is False
    assert "value" in serializer.errors


@pytest.mark.parametrize("invalid_value", [-1, 2.5, 2.0, "0", True, False, None])
def test_strict_int_field_min_zero_still_rejects_invalid_types_and_negatives(
    invalid_value: object,
) -> None:
    """min_value=0 still enforces strict whole-number type checking and >= 0."""
    serializer = _MinZeroSerializer(data={"value": invalid_value})

    assert serializer.is_valid() is False
    assert "value" in serializer.errors
