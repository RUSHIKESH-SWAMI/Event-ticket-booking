"""Data models for the events app."""

from django.db import models
from django.utils import timezone


class Event(models.Model):
    """Scheduled event available for ticket booking."""

    class Category(models.TextChoices):
        CONCERT = "concert", "Concert"
        CONFERENCE = "conference", "Conference"
        SPORTS = "sports", "Sports"
        THEATRE = "theatre", "Theatre"

    event_code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    venue = models.CharField(max_length=255)
    category = models.CharField(max_length=20, choices=Category.choices)
    date_time = models.DateTimeField()
    ticket_price = models.DecimalField(max_digits=10, decimal_places=2)
    seats_available = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["date_time"]

    def __str__(self) -> str:
        return f"{self.event_code} - {self.name}"

    def save(self, *args: object, **kwargs: object) -> None:
        """Normalize event_code so casing/surrounding whitespace share one unique key."""
        if self.event_code:
            self.event_code = self.event_code.strip().upper()
        super().save(*args, **kwargs)

    @property
    def has_started(self) -> bool:
        """Return True once the event start time has arrived or passed."""
        return self.date_time <= timezone.now()

    @property
    def is_sold_out(self) -> bool:
        """Return True when no seats remain."""
        return self.seats_available == 0
