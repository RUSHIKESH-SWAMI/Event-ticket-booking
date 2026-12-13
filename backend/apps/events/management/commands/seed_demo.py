"""Idempotent management command to seed demo users and upcoming events."""

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.events.models import Event

User = get_user_model()


class Command(BaseCommand):
    """Create demo admin/user accounts and 12 upcoming events if not present."""

    help = "Seed demo users (admin@demo.com, user@demo.com) and 12 upcoming events."

    def handle(self, *args: object, **options: object) -> None:
        """Seed demo data idempotently."""
        if not User.objects.filter(email="admin@demo.com").exists():
            User.objects.create_superuser(
                email="admin@demo.com",
                password="Admin@12345",
                first_name="Demo",
                last_name="Admin",
            )
        if not User.objects.filter(email="user@demo.com").exists():
            User.objects.create_user(
                email="user@demo.com",
                password="User@12345",
                first_name="Demo",
                last_name="User",
            )

        base_date = timezone.now().replace(hour=18, minute=0, second=0, microsecond=0)
        demo_events = [
            {
                "event_code": "CONC-001",
                "name": "Arijit Singh Live in Concert",
                "venue": "DY Patil Stadium, Mumbai",
                "category": Event.Category.CONCERT,
                "days_ahead": 3,
                "ticket_price": Decimal("2499.00"),
                "seats_available": 180,
            },
            {
                "event_code": "CONC-002",
                "name": "Indie Acoustic Sunset",
                "venue": "antiSOCIAL, Pune",
                "category": Event.Category.CONCERT,
                "days_ahead": 7,
                "ticket_price": Decimal("799.00"),
                "seats_available": 6,
            },
            {
                "event_code": "CONC-003",
                "name": "Electronic Symphony Night",
                "venue": "Palace Grounds, Bengaluru",
                "category": Event.Category.CONCERT,
                "days_ahead": 14,
                "ticket_price": Decimal("1899.00"),
                "seats_available": 0,
            },
            {
                "event_code": "CONF-001",
                "name": "PyCon India Summit 2027",
                "venue": "HICC Novotel, Hyderabad",
                "category": Event.Category.CONFERENCE,
                "days_ahead": 10,
                "ticket_price": Decimal("3500.00"),
                "seats_available": 120,
            },
            {
                "event_code": "CONF-002",
                "name": "AI & Craftsmanship Meetup",
                "venue": "T-Hub, Hyderabad",
                "category": Event.Category.CONFERENCE,
                "days_ahead": 18,
                "ticket_price": Decimal("0.00"),
                "seats_available": 60,
            },
            {
                "event_code": "CONF-003",
                "name": "Cloud Native Architecture Day",
                "venue": "Jio World Convention Centre, Mumbai",
                "category": Event.Category.CONFERENCE,
                "days_ahead": 25,
                "ticket_price": Decimal("1499.00"),
                "seats_available": 90,
            },
            {
                "event_code": "SPRT-001",
                "name": "Mumbai vs Bengaluru T20 Clash",
                "venue": "Wankhede Stadium, Mumbai",
                "category": Event.Category.SPORTS,
                "days_ahead": 5,
                "ticket_price": Decimal("1250.00"),
                "seats_available": 250,
            },
            {
                "event_code": "SPRT-002",
                "name": "Pro Kabaddi Finals",
                "venue": "Gachibowli Indoor Stadium, Hyderabad",
                "category": Event.Category.SPORTS,
                "days_ahead": 12,
                "ticket_price": Decimal("650.00"),
                "seats_available": 45,
            },
            {
                "event_code": "SPRT-003",
                "name": "Indian Super League Derby",
                "venue": "Salt Lake Stadium, Kolkata",
                "category": Event.Category.SPORTS,
                "days_ahead": 21,
                "ticket_price": Decimal("500.00"),
                "seats_available": 300,
            },
            {
                "event_code": "THTR-001",
                "name": "Mughal-e-Azam: The Musical",
                "venue": "NCPA Jamshed Bhabha Theatre, Mumbai",
                "category": Event.Category.THEATRE,
                "days_ahead": 6,
                "ticket_price": Decimal("1750.00"),
                "seats_available": 40,
            },
            {
                "event_code": "THTR-002",
                "name": "Comedy Improv Collective",
                "venue": "Ranga Shankara, Bengaluru",
                "category": Event.Category.THEATRE,
                "days_ahead": 15,
                "ticket_price": Decimal("499.00"),
                "seats_available": 75,
            },
            {
                "event_code": "THTR-003",
                "name": "Classical Kathak & Storytelling",
                "venue": "Kamani Auditorium, New Delhi",
                "category": Event.Category.THEATRE,
                "days_ahead": 28,
                "ticket_price": Decimal("850.00"),
                "seats_available": 55,
            },
        ]

        for item in demo_events:
            days_ahead = item.pop("days_ahead")
            Event.objects.get_or_create(
                event_code=item["event_code"],
                defaults={
                    **item,
                    "date_time": base_date + timedelta(days=days_ahead),
                },
            )

        self.stdout.write(self.style.SUCCESS("Demo users and 12 events seeded successfully."))
