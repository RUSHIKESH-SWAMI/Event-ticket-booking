"""Business logic services for the accounts app."""

from typing import Any

from django.contrib.auth import authenticate, get_user_model
from django.db import IntegrityError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.common.exceptions import ConflictError, UnauthorizedError

User = get_user_model()


def _duplicate_email_error() -> ConflictError:
    return ConflictError(
        "A user with this email already exists.",
        code="email_already_exists",
        details={"email": ["A user with this email already exists."]},
    )


def register_user(
    *,
    email: str,
    password: str,
    first_name: str = "",
    last_name: str = "",
) -> User:
    """Create a standard user account; public registration never grants ADMIN role."""
    normalized_email = email.strip().lower()
    if User.objects.filter(email=normalized_email).exists():
        raise _duplicate_email_error()

    try:
        return User.objects.create_user(
            email=normalized_email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            role=User.Role.USER,
        )
    except IntegrityError as exc:
        raise _duplicate_email_error() from exc


def login_user(*, email: str, password: str) -> dict[str, Any]:
    """Authenticate a user by case-insensitive email and issue JWT access/refresh tokens."""
    normalized_email = email.strip().lower()
    user = authenticate(username=normalized_email, password=password)
    if user is None:
        raise UnauthorizedError(
            "Invalid email or password.",
            code="invalid_credentials",
        )

    refresh = RefreshToken.for_user(user)
    return {
        "access": str(refresh.access_token),
        "refresh": str(refresh),
        "user": user,
    }
