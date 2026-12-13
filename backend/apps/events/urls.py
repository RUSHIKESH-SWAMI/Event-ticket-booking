"""URL routing for the events app."""

from django.urls import path

from apps.events.views import EventListCreateView

app_name = "events"

urlpatterns = [
    path("events", EventListCreateView.as_view(), name="event-list-create"),
]
