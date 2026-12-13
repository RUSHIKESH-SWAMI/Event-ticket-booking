"""API views for the accounts app."""

from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.serializers import LoginSerializer, RegisterSerializer, UserSerializer
from apps.accounts.services import login_user, register_user


class RegisterView(APIView):
    """Public endpoint to register a new standard user."""

    authentication_classes: list = []
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        """Validate registration payload and delegate user creation to the service."""
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = register_user(**serializer.validated_data)
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class LoginView(APIView):
    """Public endpoint to authenticate and issue JWT tokens."""

    authentication_classes: list = []
    permission_classes = [AllowAny]

    def post(self, request: Request) -> Response:
        """Validate login credentials and return JWT pair with user profile."""
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        auth_result = login_user(**serializer.validated_data)
        return Response(
            {
                "access": auth_result["access"],
                "refresh": auth_result["refresh"],
                "user": UserSerializer(auth_result["user"]).data,
            },
            status=status.HTTP_200_OK,
        )


class MeView(APIView):
    """Protected endpoint returning the authenticated user's profile."""

    def get(self, request: Request) -> Response:
        """Return the current authenticated user."""
        return Response(UserSerializer(request.user).data, status=status.HTTP_200_OK)
