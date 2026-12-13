"""API views for the events app."""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.common.permissions import IsAdmin
from apps.events.serializers import EventInputSerializer, EventSerializer
from apps.events.services import create_event


class EventListCreateView(APIView):
    """Collection endpoint for creating events (Admin only)."""

    permission_classes = [IsAuthenticated, IsAdmin]

    def post(self, request: Request) -> Response:
        """Validate input and create a new event."""
        serializer = EventInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        event = create_event(**serializer.validated_data)
        return Response(EventSerializer(event).data, status=status.HTTP_201_CREATED)
