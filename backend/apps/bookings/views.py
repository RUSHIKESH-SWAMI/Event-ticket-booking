"""API views for the bookings app."""

from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.bookings.serializers import BookEventInputSerializer, BookingSerializer
from apps.bookings.services import book_tickets


class BookEventView(APIView):
    """Endpoint for authenticated users to book tickets for an event."""

    permission_classes = [IsAuthenticated]

    def post(self, request: Request, event_id: int) -> Response:
        """Validate ticket count and delegate atomic booking to the service."""
        serializer = BookEventInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking = book_tickets(
            user=request.user,
            event_id=event_id,
            tickets=serializer.validated_data["tickets"],
        )
        return Response(BookingSerializer(booking).data, status=status.HTTP_201_CREATED)
