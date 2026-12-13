"""Tests for the seed_demo management command."""

import pytest
from django.contrib.auth import get_user_model
from django.core.management import call_command

from apps.events.models import Event

User = get_user_model()


@pytest.mark.django_db
def test_seed_demo_command_creates_demo_data_and_is_idempotent() -> None:
    """Running seed_demo twice creates demo users and 12 events without duplicates."""
    call_command("seed_demo")
    call_command("seed_demo")

    admin = User.objects.get(email="admin@demo.com")
    demo_user = User.objects.get(email="user@demo.com")
    assert admin.role == User.Role.ADMIN
    assert admin.is_admin is True
    assert admin.check_password("Admin@12345") is True
    assert demo_user.role == User.Role.USER
    assert demo_user.check_password("User@12345") is True

    events = Event.objects.all()
    assert events.count() == 12
    assert set(events.values_list("category", flat=True)) == {
        Event.Category.CONCERT,
        Event.Category.CONFERENCE,
        Event.Category.SPORTS,
        Event.Category.THEATRE,
    }
    assert events.filter(seats_available=0).exists() is True
    assert events.filter(seats_available__gt=0, seats_available__lt=10).exists() is True
