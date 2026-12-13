"""Business logic services for the accounts app."""

from django.contrib.auth import get_user_model
from django.db import IntegrityError

from apps.common.exceptions import ConflictError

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
