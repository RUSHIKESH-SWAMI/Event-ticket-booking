"""URL routing for the events app."""

from django.urls import path

from apps.events.views import (
    EventAddSeatsView,
    EventDetailView,
    EventListCreateView,
    EventSearchView,
)

app_name = "events"

urlpatterns = [
    path("events", EventListCreateView.as_view(), name="event-list-create"),
    # Register /events/search before /events/<id> so "search" is never parsed as an id.
    path("events/search", EventSearchView.as_view(), name="event-search"),
    path("events/<int:event_id>", EventDetailView.as_view(), name="event-detail"),
    path(
        "events/<int:event_id>/add-seats",
        EventAddSeatsView.as_view(),
        name="event-add-seats",
    ),
]
