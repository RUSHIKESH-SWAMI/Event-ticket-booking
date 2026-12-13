"""URL routing for the bookings app."""

from django.urls import path

from apps.bookings.views import BookEventView, MyBookingsView

app_name = "bookings"

urlpatterns = [
    path("events/<int:event_id>/book", BookEventView.as_view(), name="book-event"),
    path("bookings/me", MyBookingsView.as_view(), name="my-bookings"),
]
