"""API views for the events app."""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsAdmin
from apps.events.selectors import (
    get_event_by_id,
    list_upcoming_events,
    search_upcoming_events,
)
from apps.events.serializers import (
    AddSeatsSerializer,
    EventInputSerializer,
    EventSearchQuerySerializer,
    EventSerializer,
)
from apps.events.services import add_seats_to_event, create_event, delete_event, update_event


class EventListCreateView(APIView):
    """Collection endpoint: any authenticated user can list; admins can create."""

    def get_permissions(self) -> list:
        """Require IsAdmin only for event creation."""
        if self.request.method == "POST":
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticated()]

    def get(self, request: Request) -> Response:
        """Return all upcoming events ordered by date_time ascending."""
        events = list_upcoming_events()
        return Response(EventSerializer(events, many=True).data, status=status.HTTP_200_OK)

    def post(self, request: Request) -> Response:
        """Validate input and create a new event."""
        serializer = EventInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = create_event(**serializer.validated_data)
        return Response(EventSerializer(event).data, status=status.HTTP_201_CREATED)


class EventSearchView(APIView):
    """Search and filter upcoming events using query parameters."""

    permission_classes = [IsAuthenticated]

    def get(self, request: Request) -> Response:
        """Validate query parameters and return matching upcoming events."""
        serializer = EventSearchQuerySerializer(data=request.query_params)
        serializer.is_valid(raise_exception=True)
        events = search_upcoming_events(**serializer.validated_data)
        return Response(EventSerializer(events, many=True).data, status=status.HTTP_200_OK)


class EventDetailView(APIView):
    """Detail endpoint: authenticated users can retrieve; admins can update/delete."""

    def get_permissions(self) -> list:
        """Require IsAdmin for mutating methods."""
        if self.request.method in ("PUT", "DELETE"):
            return [IsAuthenticated(), IsAdmin()]
        return [IsAuthenticated()]

    def get(self, request: Request, event_id: int) -> Response:
        """Return details for a single event."""
        event = get_event_by_id(event_id)
        return Response(EventSerializer(event).data, status=status.HTTP_200_OK)

    def put(self, request: Request, event_id: int) -> Response:
        """Validate input and fully update an existing event."""
        event = get_event_by_id(event_id)
        serializer = EventInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        updated = update_event(event, **serializer.validated_data)
        return Response(EventSerializer(updated).data, status=status.HTTP_200_OK)

    def delete(self, request: Request, event_id: int) -> Response:
        """Delete an existing event."""
        event = get_event_by_id(event_id)
        delete_event(event)
        return Response(status=status.HTTP_204_NO_CONTENT)


class EventAddSeatsView(APIView):
    """Admin-only endpoint to increment available seats on an event."""

    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request: Request, event_id: int) -> Response:
        """Validate positive integer seat count and add atomically."""
        serializer = AddSeatsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = add_seats_to_event(
            event_id=event_id,
            seats=serializer.validated_data["seats"],
        )
        return Response(EventSerializer(event).data, status=status.HTTP_200_OK)
