"""Data models for the bookings app."""

from django.conf import settings
from django.db import models


class Booking(models.Model):
    """Ticket booking record linking a user to an event with a price snapshot."""

    class Status(models.TextChoices):
        CONFIRMED = "confirmed", "Confirmed"
        CANCELLED = "cancelled", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="bookings",
    )
    event = models.ForeignKey(
        "events.Event",
        on_delete=models.PROTECT,
        related_name="bookings",
    )
    tickets = models.PositiveIntegerField()
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.CONFIRMED,
    )
    booked_at = models.DateTimeField(auto_now_add=True)
    cancelled_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-booked_at", "-id"]

    def __str__(self) -> str:
        return f"Booking #{self.pk} ({self.user_id} -> {self.event_id})"

    @property
    def can_cancel(self) -> bool:
        """Return True only if booking is confirmed and the event has not started."""
        return self.status == self.Status.CONFIRMED and not self.event.has_started
