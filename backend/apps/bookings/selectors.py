"""Query selectors for the bookings app."""

from django.contrib.auth import get_user_model
from django.db.models import QuerySet

from apps.bookings.models import Booking

User = get_user_model()


def list_user_bookings(*, user: User) -> QuerySet[Booking]:
    """Return a user's bookings ordered newest first with event details preloaded."""
    return Booking.objects.select_related("event").filter(user=user).order_by("-booked_at", "-id")
